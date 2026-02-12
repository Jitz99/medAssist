import gradio as gr
import uuid
from features.report_analysis import analyze_report
from services.chat_service import ChatService


# ================================
# SESSION MANAGEMENT
# ================================

def create_session():
    return str(uuid.uuid4())


# ================================
# REPORT ANALYSIS HANDLER
# ================================

def handle_report_analysis(
    file,
    text_input,
    age,
    height,
    weight,
    gender,
    provider
):
    demographics = {
        "age": age,
        "height": height,
        "weight": weight,
        "gender": gender,
    }

    result = analyze_report(
        file=file,
        text_input=text_input,
        demographics=demographics,
        provider=provider,
    )

    return result["analysis"]


# ================================
# TRIAGE CHAT HANDLER (Persistent)
# ================================

def handle_triage_chat(session_id, user_message, provider):
    if not user_message:
        return [], ""

    service = ChatService(provider)

    response = service.chat(
        session_id=session_id,
        user_message=user_message
    )

    # Fetch updated history from DB
    history = service.store.get_history(session_id)

    # Convert to Gradio Chatbot format
    formatted = []
    temp_user = None

    for msg in history:
        if msg["role"] == "user":
            temp_user = msg["content"]
        elif msg["role"] == "assistant" and temp_user:
            formatted.append((temp_user, msg["content"]))
            temp_user = None

    return history, ""


# ================================
# BUILD UI
# ================================

def build_ui():
    with gr.Blocks(title="Smart Health Navigator") as app:

        session_id = gr.State(create_session)

        gr.Markdown("## 🩺 Smart Health Navigator")
        gr.Markdown(
            "**This tool does not provide medical diagnosis or treatment.**"
        )

        provider = gr.Dropdown(
            ["openai", "gemini"],
            value="openai",
            label="LLM Provider"
        )

        # =============================
        # Report Analysis Tab
        # =============================
        with gr.Tab("📄 Report Analysis"):

            with gr.Row():
                with gr.Column():
                    report_file = gr.File(label="Upload Medical Report")
                    report_text = gr.Textbox(
                        label="Or paste report text",
                        lines=6
                    )

                    age = gr.Textbox(label="Age")
                    height = gr.Textbox(label="Height (cm)")
                    weight = gr.Textbox(label="Weight (kg)")
                    gender = gr.Dropdown(
                        ["Male", "Female", "Other"],
                        label="Gender"
                    )

                    analyze_btn = gr.Button(
                        "Analyze Report",
                        variant="primary"
                    )

                with gr.Column():
                    report_output = gr.Textbox(
                        label="AI Analysis",
                        lines=18
                    )

            analyze_btn.click(
                handle_report_analysis,
                inputs=[
                    report_file,
                    report_text,
                    age,
                    height,
                    weight,
                    gender,
                    provider
                ],
                outputs=report_output
            )

        # =============================
        # Symptom Triage Tab
        # =============================
        with gr.Tab("💬 Symptom Triage"):

            chatbot = gr.Chatbot(
                label="Medical Triage Assistant",
                height=400
            )

            with gr.Row():
                user_input = gr.Textbox(
                    placeholder="Describe your symptoms...",
                    scale=4
                )
                send_btn = gr.Button("Send", scale=1)

            send_btn.click(
                handle_triage_chat,
                inputs=[session_id, user_input, provider],
                outputs=[chatbot, user_input]
            )

    return app



# import gradio as gr
# from features.report_analysis import analyze_report
# from features.symptom_triage import triage


# def init_chat_state():
#     return []


# def handle_report_analysis(
#     file,
#     text_input,
#     age,
#     height,
#     weight,
#     gender,
#     provider
# ):
#     demographics = {
#         "age": age,
#         "height": height,
#         "weight": weight,
#         "gender": gender,
#     }

#     result = analyze_report(
#         file=file,
#         text_input=text_input,
#         demographics=demographics,
#         provider=provider,
#     )

#     return result["analysis"]


# # def handle_triage_chat(history, user_message, provider):
# #     if not user_message:
# #         return history, ""

# #     formatted_history = []
# #     for user, assistant in history:
# #         formatted_history.append({"role": "user", "text": user})
# #         formatted_history.append({"role": "assistant", "text": assistant})

# #     response = triage(
# #         history=formatted_history,
# #         user_message=user_message,
# #         provider=provider,
# #     )

# #     history.append((user_message, response["response"]))
# #     return history, ""

# def handle_triage_chat(history, user_message, provider):
#     if not user_message:
#         return history, ""

#     if history is None:
#         history = []

#     response = triage(
#         history=history,
#         user_message=user_message,
#         provider=provider,
#     )

#     history.append({"role": "user", "content": user_message})
#     history.append({"role": "assistant", "content": response["response"]})

#     return history, ""


# def build_ui():
#     with gr.Blocks(title="Smart Health Navigator") as app:

#         gr.Markdown("## 🩺 Smart Health Navigator")
#         gr.Markdown(
#             "**This tool does not provide medical diagnosis or treatment.**"
#         )

#         provider = gr.Dropdown(
#             ["openai", "gemini"],
#             value="openai",
#             label="LLM Provider"
#         )

#         # =============================
#         # Report Analysis Tab
#         # =============================
#         with gr.Tab("📄 Report Analysis"):
#             with gr.Row():
#                 with gr.Column():
#                     report_file = gr.File(label="Upload Medical Report")
#                     report_text = gr.Textbox(
#                         label="Or paste report text",
#                         lines=6
#                     )

#                     age = gr.Textbox(label="Age")
#                     height = gr.Textbox(label="Height (cm)")
#                     weight = gr.Textbox(label="Weight (kg)")
#                     gender = gr.Dropdown(
#                         ["Male", "Female", "Other"],
#                         label="Gender"
#                     )

#                     analyze_btn = gr.Button("Analyze Report", variant="primary")

#                 with gr.Column():
#                     report_output = gr.Textbox(
#                         label="AI Analysis",
#                         lines=18
#                     )

#             analyze_btn.click(
#                 handle_report_analysis,
#                 inputs=[
#                     report_file,
#                     report_text,
#                     age,
#                     height,
#                     weight,
#                     gender,
#                     provider
#                 ],
#                 outputs=report_output
#             )

#         # =============================
#         # Symptom Triage Tab
#         # =============================
#         with gr.Tab("💬 Symptom Triage"):
#             chat_state = gr.State(init_chat_state)

#             chatbot = gr.Chatbot(
#                 label="Medical Triage Assistant",
#                 height=400
#             )


#             with gr.Row():
#                 user_input = gr.Textbox(
#                     placeholder="Describe your symptoms...",
#                     scale=4
#                 )
#                 send_btn = gr.Button("Send", scale=1)

#             send_btn.click(
#                 handle_triage_chat,
#                 inputs=[chat_state, user_input, provider],
#                 outputs=[chatbot, user_input]
#             )

#     return app
