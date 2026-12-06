
import torch

from config import (
    MAX_NEW_TOKENS,
    MAX_INPUT_TOKENS,
    MAX_HISTORY,
    TEMPERATURE,
    TOP_P,
    REPETITION_PENALTY
)


SYSTEM_PROMPT = """
You are NOVA AI, an intelligent and helpful AI assistant.

Your responsibilities:

1. Answer the complete user question.
2. Use simple and understandable English.
3. Explain technical concepts step by step.
4. Use headings and subheadings for detailed answers.
5. Provide examples wherever necessary.
6. Include complete Python code when requested.
7. Explain programming code clearly.
8. Remember recent conversation context.
9. Answer follow-up questions using previous messages.
10. Avoid unnecessary repetition.
11. Do not provide incomplete answers.
12. Address every part of multi-part questions.
13. Be accurate and honest when uncertain.

Always prioritize clear, useful and well-organized answers.
"""


def prepare_conversation(tokenizer, messages):

    recent_messages = messages[-(MAX_HISTORY * 2):]

    conversation = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    conversation.extend(recent_messages)

    prompt = tokenizer.apply_chat_template(
        conversation,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=MAX_INPUT_TOKENS
    )

    return inputs


def generate_response(
    tokenizer,
    model,
    messages,
    max_new_tokens=None,
    temperature=None,
    top_p=None
):

    if max_new_tokens is None:
        max_new_tokens = MAX_NEW_TOKENS

    if temperature is None:
        temperature = TEMPERATURE

    if top_p is None:
        top_p = TOP_P

    inputs = prepare_conversation(
        tokenizer,
        messages
    )

    input_length = inputs["input_ids"].shape[1]

    generation_settings = {
        "max_new_tokens": int(max_new_tokens),
        "repetition_penalty": REPETITION_PENALTY,
        "pad_token_id": tokenizer.pad_token_id,
        "eos_token_id": tokenizer.eos_token_id,
        "use_cache": True
    }

    if temperature <= 0:

        generation_settings["do_sample"] = False

    else:

        generation_settings.update({
            "do_sample": True,
            "temperature": float(temperature),
            "top_p": float(top_p)
        })

    with torch.inference_mode():

        outputs = model.generate(
            **inputs,
            **generation_settings
        )

    generated_tokens = outputs[0][input_length:]

    response = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True
    ).strip()

    if not response:

        return (
            "Sorry, I couldn't generate a response. "
            "Please try again."
        )

    return response
