<<<<<<< HEAD
"""A simple Gradio chatbot interface supporting OpenAI or NVIDIA API."""
import os
import gradio as gr
from openai import OpenAI

# Read environment variables
BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1")  # default to OpenAI
API_KEY = os.environ["API_KEY"]  # must always be set
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")  # default model
=======
"""A Gradio chatbot that supports OpenAI (incl. GPT-5) and NVIDIA NIM, with robust streaming & fallbacks."""
import os
import gradio as gr
from openai import OpenAI
from openai import BadRequestError, APIError, AuthenticationError

# -------- Config --------
BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1")
API_KEY = os.environ.get("API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME")  # optional; smart default below

IS_OPENAI = "api.openai.com" in BASE_URL
IS_NVIDIA = "integrate.api.nvidia.com" in BASE_URL

# Sensible defaults if user didn't set MODEL_NAME
if not MODEL_NAME:
    MODEL_NAME = "gpt-5" if IS_OPENAI else "openai/gpt-oss-120b"

# GPT-5 has special rules
IS_GPT5 = IS_OPENAI and MODEL_NAME.startswith("gpt-5")

# Stream only for OpenAI (NVIDIA often differs)
USE_STREAM = IS_OPENAI
>>>>>>> 61d89a26d179f4c82ccf9a9c95462fbc6639c97c

# Initialize client
client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

<<<<<<< HEAD
def respond(message, history, system_message, max_tokens, temperature, top_p):
    """Generate a response from the chatbot using OpenAI or NVIDIA API."""
    messages = [{"role": "system", "content": system_message}]
    for turn in history:
        messages.append({"role": "user", "content": turn["user"]})
        messages.append({"role": "assistant", "content": turn["assistant"]})
    messages.append({"role": "user", "content": message})

    response = ""
    completion = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=temperature,
        top_p=top_p,
        max_tokens=max_tokens,
        stream=True
    )

    for chunk in completion:
        token = chunk.choices[0].delta.content or ""
        response += token
        yield response


=======

def _safe_choice_content(choice):
    """Extract content across schemas (OpenAI: message.content; some gateways: text)."""
    if getattr(choice, "message", None) and getattr(choice.message, "content", None):
        return choice.message.content
    if getattr(choice, "text", None):
        return choice.text
    return None


def _apply_token_limit(args: dict, tokens: int):
    """Apply the right token limit parameter; default to max_completion_tokens, fallback handled in retry."""
    args["max_completion_tokens"] = tokens


def _build_request_args(messages, max_tokens, temperature, top_p, stream=True):
    """Build request args respecting model/provider constraints (esp. GPT-5)."""
    args = dict(
        model=MODEL_NAME,
        messages=messages,
        stream=stream,
    )

    # Token budget
    _apply_token_limit(args, max_tokens)

    # Sampling controls:
    # - GPT-5: no top_p; temperature must be default (1) → omit both
    # - OpenAI non-GPT-5: allow temperature/top_p
    # - NVIDIA: generally accepts temperature/top_p
    if not IS_GPT5:
        if temperature is not None:
            args["temperature"] = float(temperature)
        if top_p is not None:
            args["top_p"] = float(top_p)
    # else: omit both

    return args


def respond(message, history, system_message, max_tokens, temperature, top_p):
    """Generate a response (OpenAI or NVIDIA) with robust params, retries, and guaranteed yield."""
    # Ensure at least one yield no matter what
    yielded_any = False

    if not API_KEY:
        yield "[Config error] Missing API_KEY. Set it in Settings → Variables and secrets."
        return

    # Build messages: history already like [{"role": "...", "content": "..."}]
    messages = [{"role": "system", "content": system_message}]
    messages.extend(history)
    messages.append({"role": "user", "content": message})

    def handle_completion_stream(comp):
        nonlocal yielded_any
        partial = ""
        got_chunk = False
        for chunk in comp:
            token = getattr(chunk.choices[0].delta, "content", "") or ""
            if token:
                got_chunk = True
                partial += token
                yielded_any = True
                yield partial
        # If stream returned no chunks, fall back to non-stream once
        if not got_chunk:
            try:
                retry_args = _build_request_args(messages, max_tokens, temperature, top_p, stream=False)
                # Make sure token param present even if GPT-5 removed temp/top_p
                completion_ns = client.chat.completions.create(**retry_args)
                choice = completion_ns.choices[0]
                content = _safe_choice_content(choice) or "[Error] The model returned no content."
                yielded_any = True
                yield content
            except Exception as e2:
                yielded_any = True
                yield f"[Stream fallback error] {str(e2)}"

    def handle_completion_nonstream(comp):
        nonlocal yielded_any
        choice = comp.choices[0]
        content = _safe_choice_content(choice) or "[Error] The model returned no content."
        yielded_any = True
        yield content

    try:
        request_args = _build_request_args(messages, max_tokens, temperature, top_p, stream=USE_STREAM)
        completion = client.chat.completions.create(**request_args)
        if USE_STREAM:
            for out in handle_completion_stream(completion):
                yield out
        else:
            for out in handle_completion_nonstream(completion):
                yield out

    except BadRequestError as e:
        # Auto-recover from common param issues
        msg = getattr(e, "message", str(e))

        # Unsupported top_p → remove and retry
        if "top_p" in msg and "Unsupported parameter" in msg:
            try:
                retry_args = _build_request_args(messages, max_tokens, temperature, None, stream=USE_STREAM)
                completion = client.chat.completions.create(**retry_args)
                if USE_STREAM:
                    for out in handle_completion_stream(completion):
                        yield out
                else:
                    for out in handle_completion_nonstream(completion):
                        yield out
                return
            except Exception as e2:
                yielded_any = True
                yield f"[Bad request after retry (top_p removed)] {str(e2)}"
                return

        # Unsupported temperature value/parameter → remove and retry
        if "temperature" in msg and ("Unsupported parameter" in msg or "Unsupported value" in msg):
            try:
                retry_args = _build_request_args(messages, max_tokens, None, top_p, stream=USE_STREAM)
                completion = client.chat.completions.create(**retry_args)
                if USE_STREAM:
                    for out in handle_completion_stream(completion):
                        yield out
                else:
                    for out in handle_completion_nonstream(completion):
                        yield out
                return
            except Exception as e2:
                yielded_any = True
                yield f"[Bad request after retry (temperature removed)] {str(e2)}"
                return

        # Token param name mismatch → swap to legacy 'max_tokens' and retry
        if "max_completion_tokens" in msg and "unsupported" in msg.lower():
            try:
                retry_args = _build_request_args(messages, max_tokens, temperature, top_p, stream=USE_STREAM)
                retry_args.pop("max_completion_tokens", None)
                retry_args["max_tokens"] = max_tokens
                completion = client.chat.completions.create(**retry_args)
                if USE_STREAM:
                    for out in handle_completion_stream(completion):
                        yield out
                else:
                    for out in handle_completion_nonstream(completion):
                        yield out
                return
            except Exception as e2:
                yielded_any = True
                yield f"[Bad request after retry (token param swap)] {str(e2)}"
                return

        # Otherwise surface the error
        yielded_any = True
        yield f"[Bad request] {msg}\n\nCheck MODEL_NAME and parameters for this provider/model."

    except AuthenticationError:
        yielded_any = True
        yield "[Auth error] Your API_KEY is invalid for the selected BASE_URL."
    except APIError as e:
        yielded_any = True
        yield f"[API error] {getattr(e, 'message', str(e))}"
    except Exception as e:
        yielded_any = True
        yield f"[Unexpected error] {str(e)}"
    finally:
        # Guarantee at least one yield to avoid StopAsyncIteration in Gradio
        if not yielded_any:
            yield "[No output] The model returned no content."
            

# -------- UI --------
>>>>>>> 61d89a26d179f4c82ccf9a9c95462fbc6639c97c
chatbot = gr.ChatInterface(
    respond,
    type="messages",
    additional_inputs=[
        gr.Textbox(value="You are a friendly chatbot.", label="System message"),
<<<<<<< HEAD
        gr.Slider(1, 2048, value=512, step=1, label="Max new tokens"),
        gr.Slider(0.1, 2.0, value=0.7, step=0.1, label="Temperature"),
        gr.Slider(0.1, 1.0, value=0.95, step=0.05, label="Top-p"),
=======
        gr.Slider(1, 4096, value=512, step=1, label="Max new tokens"),
        gr.Slider(0.1, 2.0, value=1.0, step=0.1, label="Temperature"),  # GPT-5 ignores; code omits when needed
        gr.Slider(0.1, 1.0, value=0.95, step=0.05, label="Top-p"),      # GPT-5 unsupported; code omits when needed
>>>>>>> 61d89a26d179f4c82ccf9a9c95462fbc6639c97c
    ],
)

if __name__ == "__main__":
    chatbot.launch()
