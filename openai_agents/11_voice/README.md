👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 11. Voice

[Course overview](../README.md)

## Goal
Talk to an agent by voice.

## What you'll learn
- Use `VoicePipeline` with recorded or streamed audio
- Use `RealtimeAgent` and `RealtimeRunner`

## Key takeaways
- A voice pipeline is speech to text, then an agent, then text to speech.
- Realtime uses a realtime model over a live connection.
- Spoken words cannot be taken back, which affects how you check replies.

## Examples

### Static voice
**What it does:** Records 5 seconds, then replies aloud. Spanish and French go to their own agents. Weather is random.

> **Known issue:** The callbacks base class defines only `on_run`, so `on_tool_call` and `on_handoff` may never fire.

Run from the `openai_agents` folder:
```bash
uv run --extra voice 11_voice/static/agent.py
```

**Code:** [`static/agent.py`](./static/agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports and model
import asyncio
import os
import random

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "").strip() or "gpt-6-luna"

import numpy as np

from agents import Agent, function_tool
from agents.extensions.handoff_prompt import prompt_with_handoff_instructions
from agents.voice import (
    AudioInput,
    SingleAgentVoiceWorkflow,
    SingleAgentWorkflowCallbacks,
    VoicePipeline,
)

try:
    from .util import AudioPlayer, record_audio
except ImportError:  # running directly as a script: `python agent.py`
    from util import AudioPlayer, record_audio

"""
This is a simple example that uses a recorded audio buffer. Run it via:
`python -m ai_agent_framework_crash_course.openai_sdk_crash_course.11_voice.static.agent`

1. You can record an audio clip in the terminal.
2. The pipeline automatically transcribes the audio.
3. The agent workflow is a simple one that starts at the Assistant agent.
4. The output of the agent is streamed to the audio player.

Try examples like:
- Tell me a joke (will respond with a joke)
- What's the weather in Tokyo? (will call the `get_weather` tool and then speak)
- Hola, como estas? (will handoff to the spanish agent)
"""


# 2. Demo tools (weather is random)
@function_tool
def get_weather(city: str) -> str:
    """Get the weather for a given city."""
    print(f"[debug] get_weather called with city: {city}")
    choices = ["sunny", "cloudy", "rainy", "snowy"]
    return f"The weather in {city} is {random.choice(choices)}."


@function_tool
def get_time() -> str:
    """Get the current time."""
    import datetime
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    print(f"[debug] get_time called, current time: {current_time}")
    return f"The current time is {current_time}."


@function_tool
def calculate_tip(bill_amount: float, tip_percentage: float = 15.0) -> str:
    """Calculate tip amount for a bill."""
    tip_amount = bill_amount * (tip_percentage / 100)
    total_amount = bill_amount + tip_amount
    print(f"[debug] calculate_tip called with bill: ${bill_amount}, tip: {tip_percentage}%")
    return f"For a bill of ${bill_amount:.2f} with {tip_percentage}% tip, the tip is ${tip_amount:.2f} and total is ${total_amount:.2f}."


# 3. Language agents and main assistant
spanish_agent = Agent(
    name="Spanish",
    handoff_description="A spanish speaking agent.",
    instructions=prompt_with_handoff_instructions(
        "You're speaking to a human, so be polite and concise. Speak in Spanish only. "
        "Help with weather, time, and calculations as needed."
    ),
    model=OPENAI_MODEL,
    tools=[get_weather, get_time, calculate_tip]
)

french_agent = Agent(
    name="French",
    handoff_description="A french speaking agent.",
    instructions=prompt_with_handoff_instructions(
        "You're speaking to a human, so be polite and concise. Speak in French only. "
        "Help with weather, time, and calculations as needed."
    ),
    model=OPENAI_MODEL,
    tools=[get_weather, get_time, calculate_tip]
)

agent = Agent(
    name="Assistant",
    instructions=prompt_with_handoff_instructions(
        """You're speaking to a human, so be polite and concise. 
        
        You can help with:
        - Weather information for any city
        - Current time
        - Tip calculations
        - General conversation and jokes
        
        Language handling:
        - If the user speaks in Spanish, handoff to the Spanish agent
        - If the user speaks in French, handoff to the French agent
        - Otherwise, respond in English
        
        Keep responses conversational and friendly for voice interaction."""
    ),
    model=OPENAI_MODEL,
    handoffs=[spanish_agent, french_agent],
    tools=[get_weather, get_time, calculate_tip],
)


# 4. Debug callbacks
class WorkflowCallbacks(SingleAgentWorkflowCallbacks):
    """Custom callbacks to monitor the voice workflow."""
    
    def on_run(self, workflow: SingleAgentVoiceWorkflow, transcription: str) -> None:
        """Called when the workflow runs with a new transcription."""
        print(f"[debug] 🎯 Workflow running with transcription: '{transcription}'")
    
    def on_tool_call(self, tool_name: str, arguments: dict) -> None:
        """Called when a tool is about to be executed."""
        print(f"[debug] 🔧 Tool call: {tool_name} with args: {arguments}")
    
    def on_handoff(self, from_agent: str, to_agent: str) -> None:
        """Called when a handoff occurs between agents."""
        print(f"[debug] 🔄 Handoff from {from_agent} to {to_agent}")


# 5. Record, process, play
async def main():
    """Main function to run the static voice agent example."""
    print("🎙️ Static Voice Agent Demo")
    print("=" * 50)
    print()
    
    # Create the voice pipeline with our agent and callbacks
    pipeline = VoicePipeline(
        workflow=SingleAgentVoiceWorkflow(agent, callbacks=WorkflowCallbacks())
    )
    
    print("This demo will:")
    print("1. 🎤 Record your voice for a few seconds")
    print("2. 🔄 Transcribe your speech to text")
    print("3. 🤖 Process with AI agent")
    print("4. 🔊 Convert response back to speech")
    print()
    
    # Record audio input
    try:
        audio_buffer = record_audio(duration=5.0)
        print(f"📊 Recorded {len(audio_buffer)} audio samples")
        
        # Create audio input for the pipeline
        audio_input = AudioInput(buffer=audio_buffer)
        
        # Run the voice pipeline
        print("\n🔄 Processing with voice pipeline...")
        result = await pipeline.run(audio_input)
        
        # Play the result audio
        print("🔊 Playing AI response...")
        
        with AudioPlayer() as player:
            audio_chunks_received = 0
            lifecycle_events = 0
            
            async for event in result.stream():
                if event.type == "voice_stream_event_audio":
                    player.add_audio(event.data)
                    audio_chunks_received += 1
                    if audio_chunks_received % 10 == 0:  # Progress indicator
                        print(f"🎵 Received {audio_chunks_received} audio chunks...")
                
                elif event.type == "voice_stream_event_lifecycle":
                    lifecycle_events += 1
                    print(f"📋 Lifecycle event: {event.event}")
                
                elif event.type == "voice_stream_event_error":
                    print(f"❌ Error event: {event.error}")
            
            # Add 1 second of silence to ensure the audio finishes playing
            print("🔇 Adding silence buffer...")
            player.add_audio(np.zeros(24000 * 1, dtype=np.int16))
            
            print(f"\n✅ Voice interaction complete!")
            print(f"📊 Statistics:")
            print(f"   - Audio chunks played: {audio_chunks_received}")
            print(f"   - Lifecycle events: {lifecycle_events}")
    
    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user.")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


# 6. Example phrases
def demo_with_examples():
    """Run multiple example scenarios for demonstration."""
    examples = [
        "Tell me a joke",
        "What's the weather in New York?",
        "What time is it?",
        "Calculate a 20% tip on a $50 bill",
        "Hola, como estas?",  # Spanish handoff
        "Bonjour, comment allez-vous?"  # French handoff
    ]
    
    print("🎭 Demo Examples:")
    for i, example in enumerate(examples, 1):
        print(f"{i}. {example}")
    print()
    print("You can try saying any of these examples when recording!")


if __name__ == "__main__":
    print("🚀 OpenAI Agents SDK - Static Voice Demo")
    print("=" * 60)
    
    # Show example prompts
    demo_with_examples()
    
    # Run the main demo
    asyncio.run(main())
```

**Helper:** [`static/util.py`](./static/util.py)

<details><summary>Show code</summary>

```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Audio recording and playback helpers.
import threading
import time
from typing import Optional

import numpy as np
import sounddevice as sd


class AudioPlayer:
    """A simple audio player using sounddevice for real-time audio playback."""
    
    def __init__(self, sample_rate: int = 24000, channels: int = 1, dtype=np.int16):
        self.sample_rate = sample_rate
        self.channels = channels
        self.dtype = dtype
        self.stream: Optional[sd.OutputStream] = None
        self._stop_event = threading.Event()
    
    def __enter__(self):
        """Context manager entry - start the audio stream."""
        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype=self.dtype
        )
        self.stream.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - stop and close the audio stream."""
        if self.stream:
            self.stream.stop()
            self.stream.close()
    
    def add_audio(self, audio_data: np.ndarray):
        """Add audio data to be played immediately."""
        if self.stream and not self._stop_event.is_set():
            try:
                self.stream.write(audio_data)
            except Exception as e:
                print(f"[error] Failed to play audio: {e}")
    
    def stop(self):
        """Stop the audio player."""
        self._stop_event.set()


def record_audio(
    duration: float = 5.0,
    sample_rate: int = 24000,
    channels: int = 1,
    dtype=np.int16
) -> np.ndarray:
    """
    Record audio from the microphone for a specified duration.
    
    Args:
        duration: Recording duration in seconds
        sample_rate: Audio sample rate (Hz)
        channels: Number of audio channels
        dtype: Audio data type
    
    Returns:
        Recorded audio as numpy array
    """
    print(f"🎤 Recording audio for {duration} seconds... Press Ctrl+C to stop early.")
    print("Say something now!")
    
    recording_started = time.monotonic()
    try:
        # Record audio
        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=channels,
            dtype=dtype
        )
        
        # Wait for recording to complete
        sd.wait()
        
        print("✅ Recording completed!")
        
        # Convert to 1D array if mono
        if channels == 1:
            recording = recording.flatten()
        
        return recording.astype(dtype)
        
    except KeyboardInterrupt:
        print("\n⏹️ Recording stopped by user.")
        sd.stop()
        if 'recording' in locals():
            elapsed = time.monotonic() - recording_started
            captured_frames = max(0, int(elapsed * sample_rate))
            partial = recording[:captured_frames]
            if channels == 1:
                partial = partial.flatten()
            return partial.astype(dtype)
        else:
            # Return empty array if no recording was captured
            return np.zeros(sample_rate, dtype=dtype)
    
    except Exception as e:
        print(f"❌ Recording failed: {e}")
        return np.zeros(sample_rate, dtype=dtype)


def create_silence(duration: float = 1.0, sample_rate: int = 24000, dtype=np.int16) -> np.ndarray:
    """
    Create a buffer of silence for the specified duration.
    
    Args:
        duration: Duration of silence in seconds
        sample_rate: Audio sample rate (Hz)
        dtype: Audio data type
    
    Returns:
        Silence buffer as numpy array
    """
    return np.zeros(int(duration * sample_rate), dtype=dtype)


def save_audio(audio_data: np.ndarray, filename: str, sample_rate: int = 24000):
    """
    Save audio data to a WAV file.
    
    Args:
        audio_data: Audio data as numpy array
        filename: Output filename (should end with .wav)
        sample_rate: Audio sample rate (Hz)
    """
    try:
        import soundfile as sf
        sf.write(filename, audio_data, sample_rate)
        print(f"✅ Audio saved to {filename}")
    except ImportError:
        print("❌ soundfile package required for saving audio. Install with: pip install soundfile")
    except Exception as e:
        print(f"❌ Failed to save audio: {e}")


def load_audio(filename: str, sample_rate: int = 24000, dtype=np.int16) -> np.ndarray:
    """
    Load audio data from a WAV file.
    
    Args:
        filename: Input filename
        sample_rate: Target sample rate (will resample if different)
        dtype: Target data type
    
    Returns:
        Audio data as numpy array
    """
    try:
        import soundfile as sf
        audio_data, original_sr = sf.read(filename)
        
        # Resample if necessary
        if original_sr != sample_rate:
            import librosa
            audio_data = librosa.resample(audio_data, orig_sr=original_sr, target_sr=sample_rate)
        
        # Convert to target dtype
        if dtype == np.int16:
            audio_data = (audio_data * 32767).astype(np.int16)
        
        return audio_data
        
    except ImportError:
        print("❌ soundfile and librosa packages required for loading audio.")
        print("Install with: pip install soundfile librosa")
        return np.zeros(sample_rate, dtype=dtype)
    except Exception as e:
        print(f"❌ Failed to load audio: {e}")
        return np.zeros(sample_rate, dtype=dtype)
```

</details>

### Streamed voice
**What it does:** An ongoing spoken conversation. Reminders and news are fake.

> **Tip:** Use headphones so the agent does not hear its own voice.

Run from the `openai_agents` folder:
```bash
uv run --extra voice 11_voice/streamed/agent.py
```

**Code:** [`streamed/agent.py`](./streamed/agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Changed: fixed calls that failed with openai-agents 0.30.0.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports and model
import asyncio
import os
import random
import threading
import time

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "").strip() or "gpt-6-luna"

import numpy as np

from agents import Agent, function_tool
from agents.extensions.handoff_prompt import prompt_with_handoff_instructions
from agents.voice import (
    StreamedAudioInput,
    SingleAgentVoiceWorkflow,
    SingleAgentWorkflowCallbacks,
    VoicePipeline,
)

try:
    from .util import AudioPlayer, StreamedAudioRecorder, create_silence
except ImportError:  # running directly as a script: `python agent.py`
    from util import AudioPlayer, StreamedAudioRecorder, create_silence

"""
This is a streaming voice example that processes audio in real-time. Run it via:
`python -m ai_agent_framework_crash_course.openai_sdk_crash_course.11_voice.streamed.agent`

1. The pipeline continuously listens for audio input.
2. It automatically detects when you start and stop speaking.
3. The agent workflow processes speech in real-time.
4. The output is streamed back to you as audio.

This example demonstrates:
- Real-time speech detection and processing
- Streaming audio input and output
- Activity detection for turn-based conversation
- Interruption handling and turn management

Try examples like:
- Start speaking and the agent will respond when you finish
- Try multiple turns of conversation
- Test language handoffs with Spanish or French
"""


# 2. Demo tools
@function_tool
def get_weather(city: str) -> str:
    """Get the weather for a given city."""
    print(f"[debug] get_weather called with city: {city}")
    choices = ["sunny", "cloudy", "rainy", "snowy"]
    return f"The weather in {city} is {random.choice(choices)}."


@function_tool
def get_time() -> str:
    """Get the current time."""
    import datetime
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    print(f"[debug] get_time called, current time: {current_time}")
    return f"The current time is {current_time}."


@function_tool
def set_reminder(message: str, minutes: int = 5) -> str:
    """Set a simple reminder (demo function)."""
    print(f"[debug] set_reminder called: '{message}' in {minutes} minutes")
    return f"Reminder set: '{message}' in {minutes} minutes. (This is a demo - no actual reminder will be triggered)"


@function_tool
def get_news_summary() -> str:
    """Get a brief news summary (demo function)."""
    print("[debug] get_news_summary called")
    # Mock news items
    news_items = [
        "Technology stocks continue to rise amid AI developments",
        "Climate change summit reaches new international agreements",
        "Space exploration mission launches successfully",
        "New renewable energy projects announced globally"
    ]
    selected_news = random.choice(news_items)
    return f"Here's a news update: {selected_news}. This is a demo news summary."


# 3. Language agents and main assistant
spanish_agent = Agent(
    name="Spanish",
    handoff_description="A spanish speaking agent.",
    instructions=prompt_with_handoff_instructions(
        "You're speaking to a human in real-time, so be polite and concise. Speak in Spanish only. "
        "Help with weather, time, reminders, and news as needed. Keep responses brief for voice interaction."
    ),
    model=OPENAI_MODEL,
    tools=[get_weather, get_time, set_reminder, get_news_summary]
)

french_agent = Agent(
    name="French", 
    handoff_description="A french speaking agent.",
    instructions=prompt_with_handoff_instructions(
        "You're speaking to a human in real-time, so be polite and concise. Speak in French only. "
        "Help with weather, time, reminders, and news as needed. Keep responses brief for voice interaction."
    ),
    model=OPENAI_MODEL,
    tools=[get_weather, get_time, set_reminder, get_news_summary]
)

agent = Agent(
    name="Assistant",
    instructions=prompt_with_handoff_instructions(
        """You're speaking to a human in real-time voice conversation, so be polite and concise.
        
        You can help with:
        - Weather information for any city
        - Current time
        - Setting reminders (demo)
        - News summaries (demo)
        - General conversation
        
        Language handling:
        - If the user speaks in Spanish, handoff to the Spanish agent
        - If the user speaks in French, handoff to the French agent
        - Otherwise, respond in English
        
        Keep responses brief and conversational since this is a voice interface.
        Acknowledge when users switch topics or ask follow-up questions."""
    ),
    model=OPENAI_MODEL,
    handoffs=[spanish_agent, french_agent],
    tools=[get_weather, get_time, set_reminder, get_news_summary],
)


# 4. Debug callbacks
class StreamingWorkflowCallbacks(SingleAgentWorkflowCallbacks):
    """Custom callbacks to monitor the streaming voice workflow."""
    
    def __init__(self):
        self.turn_count = 0
        self.start_time = time.time()
    
    def on_run(self, workflow: SingleAgentVoiceWorkflow, transcription: str) -> None:
        """Called when the workflow runs with a new transcription."""
        self.turn_count += 1
        print(f"\n[debug] 🎯 Turn {self.turn_count} - Transcription: '{transcription}'")
    
    def on_tool_call(self, tool_name: str, arguments: dict) -> None:
        """Called when a tool is about to be executed."""
        print(f"[debug] 🔧 Tool call: {tool_name} with args: {arguments}")
    
    def on_handoff(self, from_agent: str, to_agent: str) -> None:
        """Called when a handoff occurs between agents."""
        print(f"[debug] 🔄 Handoff from {from_agent} to {to_agent}")
    
    def on_turn_start(self) -> None:
        """Called when a new turn starts."""
        elapsed = time.time() - self.start_time
        print(f"[debug] ▶️ Turn started (session time: {elapsed:.1f}s)")
    
    def on_turn_end(self) -> None:
        """Called when a turn ends."""
        print(f"[debug] ⏹️ Turn ended")


# 5. Session manager
class VoiceSessionManager:
    """Manages the voice session state and audio streams."""
    
    def __init__(self):
        self.is_running = False
        self.audio_player = None
        self.pipeline = None
        self.callbacks = StreamingWorkflowCallbacks()
        self._stop_event = threading.Event()
    
    async def start_session(self):
        """Start the voice session."""
        self.is_running = True
        self._stop_event.clear()
        
        # Create the voice pipeline
        self.pipeline = VoicePipeline(
            workflow=SingleAgentVoiceWorkflow(agent, callbacks=self.callbacks)
        )
        
        print("🎙️ Voice session started. Start speaking...")
        print("💡 Tips:")
        print("   - Speak clearly and pause between sentences")
        print("   - Try asking about weather, time, or setting reminders")
        print("   - Say something in Spanish or French to test language handoffs")
        print("   - Press Ctrl+C to end the session")
        print()
        
        # Start audio recording and processing
        await self._run_streaming_session()
    
    async def _run_streaming_session(self):
        """Run the main streaming session loop."""
        with StreamedAudioRecorder() as recorder:
            with AudioPlayer() as player:
                self.audio_player = player
                
                # Create streamed audio input
                streamed_input = StreamedAudioInput()
                
                # Start the pipeline processing
                result = await self.pipeline.run(streamed_input)
                
                # Create tasks for audio input and output processing
                input_task = asyncio.create_task(self._process_audio_input(recorder, streamed_input))
                output_task = asyncio.create_task(self._process_audio_output(result))
                
                try:
                    # Run both tasks concurrently
                    await asyncio.gather(input_task, output_task)
                except asyncio.CancelledError:
                    print("\n🛑 Session cancelled")
                finally:
                    # Cleanup
                    # Fixed: None marks the end of the audio
                    await streamed_input.add_audio(None)
                    self.is_running = False
    
    # 6. Microphone in (use headphones so the agent does not hear itself)
    async def _process_audio_input(self, recorder: StreamedAudioRecorder, streamed_input: StreamedAudioInput):
        """Process incoming audio from the microphone."""
        print("🎤 Listening for audio input...")
        
        while self.is_running and not self._stop_event.is_set():
            if recorder.has_audio():
                audio_chunk = recorder.get_audio_chunk()
                if audio_chunk is not None:
                    # Push audio to the pipeline
                    # Fixed: the method is add_audio, and it must be awaited
                    await streamed_input.add_audio(audio_chunk)
            
            # Small delay to prevent busy waiting
            await asyncio.sleep(0.01)
        
        print("⏹️ Audio input processing stopped")
    
    # 7. Audio out
    async def _process_audio_output(self, result):
        """Process outgoing audio to the speakers."""
        print("🔊 Ready to play audio responses...")
        
        audio_chunks_count = 0
        
        async for event in result.stream():
            if self._stop_event.is_set():
                break
                
            if event.type == "voice_stream_event_audio":
                if self.audio_player:
                    self.audio_player.add_audio(event.data)
                    audio_chunks_count += 1
                    
                    # Progress indicator for long responses
                    if audio_chunks_count % 20 == 0:
                        print(f"🎵 Playing response... ({audio_chunks_count} chunks)")
            
            elif event.type == "voice_stream_event_lifecycle":
                if event.event == "turn_started":
                    print("🔄 AI is processing your speech...")
                elif event.event == "turn_ended":
                    print("✅ AI response complete. You can speak again.")
                    # Add a small silence buffer between turns
                    if self.audio_player:
                        self.audio_player.add_audio(create_silence(0.5))
            
            elif event.type == "voice_stream_event_error":
                print(f"❌ Voice error: {event.error}")
        
        print("⏹️ Audio output processing stopped")
    
    def stop_session(self):
        """Stop the voice session."""
        self.is_running = False
        self._stop_event.set()
        print("\n🛑 Stopping voice session...")


# 8. Start
async def main():
    """Main function to run the streamed voice agent example."""
    print("🎙️ Streaming Voice Agent Demo")
    print("=" * 50)
    print()
    
    session_manager = VoiceSessionManager()
    
    try:
        await session_manager.start_session()
    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user.")
        session_manager.stop_session()
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n👋 Voice session ended. Thanks for trying the demo!")


def show_streaming_features():
    """Display information about streaming voice features."""
    print("🌊 Streaming Voice Features:")
    print("=" * 40)
    print()
    print("✨ Real-time Features:")
    print("  • Continuous audio input processing")
    print("  • Automatic speech activity detection")
    print("  • Real-time agent response streaming")
    print("  • Turn-based conversation management")
    print()
    print("🔧 Advanced Capabilities:")
    print("  • Multi-language support with agent handoffs")
    print("  • Tool calling during voice conversation")
    print("  • Streaming callbacks for monitoring")
    print("  • Interruption handling (via lifecycle events)")
    print()
    print("🎯 Try These Commands:")
    print("  • 'What's the weather in Paris?'")
    print("  • 'What time is it?'")
    print("  • 'Set a reminder to call mom in 10 minutes'")
    print("  • 'Give me a news summary'")
    print("  • 'Hola, ¿cómo estás?' (Spanish)")
    print("  • 'Bonjour, comment ça va?' (French)")
    print()


if __name__ == "__main__":
    print("🚀 OpenAI Agents SDK - Streaming Voice Demo")
    print("=" * 60)
    
    # Show streaming features
    show_streaming_features()
    
    # Run the main demo
    asyncio.run(main())
```

**Helper:** [`streamed/util.py`](./streamed/util.py)

<details><summary>Show code</summary>

```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Streaming audio helpers.
import threading
import time
from typing import Optional

import numpy as np
import sounddevice as sd


class AudioPlayer:
    """A simple audio player using sounddevice for real-time audio playback."""
    
    def __init__(self, sample_rate: int = 24000, channels: int = 1, dtype=np.int16):
        self.sample_rate = sample_rate
        self.channels = channels
        self.dtype = dtype
        self.stream: Optional[sd.OutputStream] = None
        self._stop_event = threading.Event()
    
    def __enter__(self):
        """Context manager entry - start the audio stream."""
        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype=self.dtype
        )
        self.stream.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - stop and close the audio stream."""
        if self.stream:
            self.stream.stop()
            self.stream.close()
    
    def add_audio(self, audio_data: np.ndarray):
        """Add audio data to be played immediately."""
        if self.stream and not self._stop_event.is_set():
            try:
                self.stream.write(audio_data)
            except Exception as e:
                print(f"[error] Failed to play audio: {e}")
    
    def stop(self):
        """Stop the audio player."""
        self._stop_event.set()


class StreamedAudioRecorder:
    """A streaming audio recorder that captures audio in real-time."""
    
    def __init__(self, sample_rate: int = 24000, channels: int = 1, dtype=np.int16, chunk_size: int = 1024):
        self.sample_rate = sample_rate
        self.channels = channels
        self.dtype = dtype
        self.chunk_size = chunk_size
        self.stream: Optional[sd.InputStream] = None
        self._audio_queue = []
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
    
    def __enter__(self):
        """Context manager entry - start the audio stream."""
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype=self.dtype,
            blocksize=self.chunk_size,
            callback=self._audio_callback
        )
        self.stream.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - stop and close the audio stream."""
        self._stop_event.set()
        if self.stream:
            self.stream.stop()
            self.stream.close()
    
    def _audio_callback(self, indata, frames, time, status):
        """Callback function for audio input stream."""
        if status:
            print(f"[warning] Audio input status: {status}")
        
        with self._lock:
            # Convert to the correct format and add to queue
            audio_chunk = indata.copy().flatten().astype(self.dtype)
            self._audio_queue.append(audio_chunk)
    
    def get_audio_chunk(self) -> Optional[np.ndarray]:
        """Get the next available audio chunk."""
        with self._lock:
            if self._audio_queue:
                return self._audio_queue.pop(0)
            return None
    
    def has_audio(self) -> bool:
        """Check if there's audio data available."""
        with self._lock:
            return len(self._audio_queue) > 0
    
    def stop(self):
        """Stop the recorder."""
        self._stop_event.set()


def record_audio(
    duration: float = 5.0,
    sample_rate: int = 24000,
    channels: int = 1,
    dtype=np.int16
) -> np.ndarray:
    """
    Record audio from the microphone for a specified duration.
    
    Args:
        duration: Recording duration in seconds
        sample_rate: Audio sample rate (Hz)
        channels: Number of audio channels
        dtype: Audio data type
    
    Returns:
        Recorded audio as numpy array
    """
    print(f"🎤 Recording audio for {duration} seconds... Press Ctrl+C to stop early.")
    print("Say something now!")
    
    recording_started = time.monotonic()
    try:
        # Record audio
        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=channels,
            dtype=dtype
        )
        
        # Wait for recording to complete
        sd.wait()
        
        print("✅ Recording completed!")
        
        # Convert to 1D array if mono
        if channels == 1:
            recording = recording.flatten()
        
        return recording.astype(dtype)
        
    except KeyboardInterrupt:
        print("\n⏹️ Recording stopped by user.")
        sd.stop()
        if 'recording' in locals():
            elapsed = time.monotonic() - recording_started
            captured_frames = max(0, int(elapsed * sample_rate))
            partial = recording[:captured_frames]
            if channels == 1:
                partial = partial.flatten()
            return partial.astype(dtype)
        else:
            # Return empty array if no recording was captured
            return np.zeros(sample_rate, dtype=dtype)
    
    except Exception as e:
        print(f"❌ Recording failed: {e}")
        return np.zeros(sample_rate, dtype=dtype)


def create_silence(duration: float = 1.0, sample_rate: int = 24000, dtype=np.int16) -> np.ndarray:
    """
    Create a buffer of silence for the specified duration.
    
    Args:
        duration: Duration of silence in seconds
        sample_rate: Audio sample rate (Hz)
        dtype: Audio data type
    
    Returns:
        Silence buffer as numpy array
    """
    return np.zeros(int(duration * sample_rate), dtype=dtype)


def save_audio(audio_data: np.ndarray, filename: str, sample_rate: int = 24000):
    """
    Save audio data to a WAV file.
    
    Args:
        audio_data: Audio data as numpy array
        filename: Output filename (should end with .wav)
        sample_rate: Audio sample rate (Hz)
    """
    try:
        import soundfile as sf
        sf.write(filename, audio_data, sample_rate)
        print(f"✅ Audio saved to {filename}")
    except ImportError:
        print("❌ soundfile package required for saving audio. Install with: pip install soundfile")
    except Exception as e:
        print(f"❌ Failed to save audio: {e}")


def load_audio(filename: str, sample_rate: int = 24000, dtype=np.int16) -> np.ndarray:
    """
    Load audio data from a WAV file.
    
    Args:
        filename: Input filename
        sample_rate: Target sample rate (will resample if different)
        dtype: Target data type
    
    Returns:
        Audio data as numpy array
    """
    try:
        import soundfile as sf
        audio_data, original_sr = sf.read(filename)
        
        # Resample if necessary
        if original_sr != sample_rate:
            import librosa
            audio_data = librosa.resample(audio_data, orig_sr=original_sr, target_sr=sample_rate)
        
        # Convert to target dtype
        if dtype == np.int16:
            audio_data = (audio_data * 32767).astype(np.int16)
        
        return audio_data
        
    except ImportError:
        print("❌ soundfile and librosa packages required for loading audio.")
        print("Install with: pip install soundfile librosa")
        return np.zeros(sample_rate, dtype=dtype)
    except Exception as e:
        print(f"❌ Failed to load audio: {e}")
        return np.zeros(sample_rate, dtype=dtype)
```

</details>

### Realtime voice
**What it does:** A live voice assistant with transfer to billing support. Its tools return fixed text.

> **Tip:** Use headphones, and allow your terminal to use the microphone.

Run from the `openai_agents` folder:
```bash
uv run --extra voice 11_voice/realtime/agent.py
```

**Code:** [`realtime/agent.py`](./realtime/agent.py)
```python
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
```
