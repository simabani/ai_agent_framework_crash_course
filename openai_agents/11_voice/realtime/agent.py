# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Changed: fixed calls that failed with openai-agents 0.30.0.
import asyncio
import os

# 1. Imports
import sounddevice as sd
from agents import function_tool
from agents.realtime import RealtimeAgent, RealtimeRunner, realtime_handoff
from dotenv import load_dotenv

"""
Basic realtime voice agent example using OpenAI's Realtime API.
Run it via: python agent.py

This demonstrates the core realtime components from the official guide:
https://openai.github.io/openai-agents-python/realtime/guide/

Core Components:
1. RealtimeAgent - Agent with instructions, tools, and handoffs
2. RealtimeRunner - Manages configuration and sessions
3. RealtimeSession - Single conversation session
4. Event handling - Process audio, transcripts, and tool calls
"""

# 2. Model, voice and turn detection
DEFAULT_REALTIME_MODEL = "gpt-realtime-2.1"


def get_realtime_model_settings():
    return {
        "model_name": os.getenv("OPENAI_REALTIME_MODEL", DEFAULT_REALTIME_MODEL),
        "voice": "alloy",
        # Fixed: request one output type; audio replies still come with a transcript
        "modalities": ["audio"],
        "input_audio_transcription": {
            "model": "gpt-transcribe"
        },
        "turn_detection": {
            "type": "server_vad",
            "threshold": 0.5,
            "silence_duration_ms": 200
        }
    }

# 3. Demo tools (they only return text)
# Basic function tool
@function_tool
def get_weather(city: str) -> str:
    """Get current weather for a city."""
    print(f"[debug] get_weather called with city: {city}")
    return f"The weather in {city} is sunny, 72°F"

@function_tool
def book_appointment(date: str, time: str, service: str) -> str:
    """Book an appointment."""
    print(f"[debug] book_appointment called: {service} on {date} at {time}")
    return f"Appointment booked for {service} on {date} at {time}"

# 4. Billing and main agents
# Specialized agent for handoffs
billing_agent = RealtimeAgent(
    name="Billing Support",
    instructions="You specialize in billing and payment issues.",
)

# Main realtime agent
agent = RealtimeAgent(
    name="Assistant",
    instructions="You are a helpful voice assistant. Keep responses brief and conversational.",
    tools=[get_weather, book_appointment],
    handoffs=[
        realtime_handoff(
            billing_agent,
            tool_description_override="Transfer to billing support",
        )
    ]
)

# 5. Audio helpers (added: the original never sent microphone audio or played replies)
SAMPLE_RATE = 24000  # the API's default 16-bit mono format
BLOCK = 2400  # 100 ms of audio


async def send_microphone(session):
    """Send microphone audio to the session"""
    loop = asyncio.get_running_loop()
    chunks: asyncio.Queue[bytes] = asyncio.Queue()

    def on_audio(indata, frames, time, status):
        loop.call_soon_threadsafe(chunks.put_nowait, bytes(indata))

    with sd.RawInputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16",
                           blocksize=BLOCK, callback=on_audio):
        while True:
            await session.send_audio(await chunks.get())


async def play_speaker(replies):
    """Play reply audio without blocking the event loop"""
    with sd.RawOutputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16") as speaker:
        while True:
            await asyncio.to_thread(speaker.write, await replies.get())


# 6. Start a session
async def main():
    """Basic realtime session example"""
    load_dotenv()

    print("🎙️ Basic Realtime Voice Agent")
    print("=" * 40)

    # Set up the runner with basic configuration
    runner = RealtimeRunner(
        starting_agent=agent,
        config={
            "model_settings": get_realtime_model_settings()
        }
    )

    # Start the session
    print("Starting realtime session...")
    session = await runner.run()

    async with session:
        print("Session started! Speak naturally, ideally with headphones.")
        print("Try: 'What's the weather in Paris?' or 'Book appointment tomorrow at 2pm'")
        print("Press Ctrl+C to end")
        print("-" * 40)

        replies: asyncio.Queue[bytes] = asyncio.Queue()
        tasks = [
            asyncio.create_task(send_microphone(session)),
            asyncio.create_task(play_speaker(replies)),
        ]
        transcript = ""
        try:
            # 7. Events
            async for event in session:
                if event.type == "audio":
                    data = event.audio.data
                    # Queue in small pieces so an interruption can stop playback
                    for start in range(0, len(data), BLOCK * 2):
                        replies.put_nowait(data[start:start + BLOCK * 2])

                elif event.type == "audio_interrupted":
                    while not replies.empty():
                        replies.get_nowait()

                elif event.type == "tool_start":
                    print(f"🔧 Tool called: {event.tool.name}")

                elif event.type == "handoff":
                    print(f"🔄 Transferred to {event.to_agent.name}")

                elif event.type == "raw_model_event":
                    if event.data.type == "input_audio_transcription_completed":
                        print(f"👤 User: {event.data.transcript}")
                    elif event.data.type == "transcript_delta":
                        transcript += event.data.delta
                    elif event.data.type == "turn_ended" and transcript:
                        print(f"🤖 Assistant: {transcript}")
                        transcript = ""

                elif event.type == "error":
                    print(f"❌ Error: {event.error}")
                    break
        finally:
            for task in tasks:
                task.cancel()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⏹️ Session ended")
