# 🤖 Alochona — Flexible Chatbot (OpenAI / NVIDIA)

**Alochona** (meaning *conversation* or *discussion*) is a friendly AI chatbot built with **Gradio**.  
It can run on either **OpenAI** or **NVIDIA NIM (gpt-oss)** models — controlled by environment variables.  

---

## 🌐 Live Demo
👉 [Try Alochona on Hugging Face Spaces](https://huggingface.co/spaces/satya00089/alochona)

---

## ✨ Features
- 💬 Real-time conversational chatbot  
- 🔄 Switch backend easily: **OpenAI** or **NVIDIA**  
- ⚡ Supports streaming responses  
- 🎛️ Adjustable parameters (temperature, top-p, max tokens, system message)  
- 🌍 Deployed on Hugging Face Spaces for instant sharing  

---

## 🚀 Getting Started (Local)

Clone the repo:
```bash
git clone https://huggingface.co/spaces/satya00089/alochona
cd alochona
````

Install dependencies:

```bash
pip install -r requirements.txt
```

Run locally:

```bash
python app.py
```

---

## 🔑 Configuration

The chatbot reads from environment variables.
In **Hugging Face Spaces**, set these in:
`Settings → Variables and secrets`.

### ▶️ NVIDIA Backend

```
BASE_URL=https://integrate.api.nvidia.com/v1
API_KEY=your_nvidia_api_key
MODEL_NAME=openai/gpt-oss-120b
```

### ▶️ OpenAI Backend

```
BASE_URL=https://api.openai.com/v1
API_KEY=your_openai_api_key
MODEL_NAME=gpt-4o-mini
```

---

## 📸 Screenshot

(Add a screenshot or GIF of the chatbot once it’s live)

---

## 📜 License

Released under the **MIT License**.
You’re free to use, modify, and share.

---

## 🙌 Acknowledgements

* [NVIDIA NIM](https://developer.nvidia.com/nim) for open-weight models
* [OpenAI](https://openai.com) for hosted models
* [Gradio](https://gradio.app) for the UI framework
* [Hugging Face Spaces](https://huggingface.co/spaces) for deployment

```
