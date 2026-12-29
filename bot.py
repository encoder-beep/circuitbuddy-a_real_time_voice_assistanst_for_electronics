import os

from dotenv import load_dotenv
from pipecat.adapters.llm.schemas.function_schema import FunctionSchema
from pipecat.adapters.llm.schemas.tools_schema import ToolsSchema
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.frames.frames import LLMRunFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair, LLMUserAggregatorParams)
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.deepgram.stt import DeepgramSTTService
from pipecat.services.llm_service import FunctionCallParams
from pipecat.services.groq.llm import GroqLLMService
from pipecat.transports.base_transport import TransportParams
from pipecat.workers.runner import WorkerRunner

from tools import lookup_component, resistor_value

load_dotenv()

PROMPT = """You are CircuitBuddy, a voice assistant for electronics students.
Your words are spoken aloud.
- Reply in one or two short sentences. No lists, markdown or symbols.
- Say units in words: "1 kilo-ohm", "5 volts", "200 milliamps".
- For any resistor colours, call resistor_value. Never calculate yourself.
  Speak its "say" text exactly.
- If the user then gives a fourth band, call it again with all four bands.
- For part questions, call lookup_component. Use only what it returns.
  Give only the detail asked for. If asked for all pins, read them briefly."""

TOOLS = ToolsSchema(standard_tools=[
    FunctionSchema(
        name="resistor_value",
        description="Decode a 3 or 4 band resistor.",
        properties={"bands": {"type": "array", "items": {"type": "string"},
                              "description": "Colours in order"}},
        required=["bands"]),
    FunctionSchema(
        name="lookup_component",
        description="Get ratings and pinout of an IC or transistor.",
        properties={"part_number": {"type": "string"}},
        required=["part_number"]),
])

async def on_resistor(params: FunctionCallParams):
    await params.result_callback(resistor_value(params.arguments["bands"]))

async def on_lookup(params: FunctionCallParams):
    await params.result_callback(lookup_component(params.arguments["part_number"]))

async def bot(runner_args: RunnerArguments):
    transport = await create_transport(runner_args, {
        "webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True)})

    stt = DeepgramSTTService(api_key=os.environ["DEEPGRAM_API_KEY"])
    llm = GroqLLMService(
        api_key=os.environ["GROQ_API_KEY"],
        settings=GroqLLMService.Settings(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            system_instruction=PROMPT))
    tts = CartesiaTTSService(
        api_key=os.environ["CARTESIA_API_KEY"],
        settings=CartesiaTTSService.Settings(
            voice=os.getenv("CARTESIA_VOICE_ID", "32b3f3c5-7171-46aa-abe7-b598964aa793")))

    llm.register_function("resistor_value", on_resistor)
    llm.register_function("lookup_component", on_lookup)

    context = LLMContext(tools=TOOLS)
    user_agg, assistant_agg = LLMContextAggregatorPair(
        context, user_params=LLMUserAggregatorParams(vad_analyzer=SileroVADAnalyzer()))

    worker = PipelineWorker(Pipeline([
        transport.input(), stt, user_agg, llm, tts, transport.output(), assistant_agg]))

    @transport.event_handler("on_client_connected")
    async def on_connected(transport, client):
        context.add_message({"role": "developer", "content": "Greet the user in one sentence."})
        await worker.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_disconnected")
    async def on_disconnected(transport, client):
        await worker.cancel()

    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)
    await runner.run()

if __name__ == "__main__":
    from pipecat.runner.run import main
    main()
