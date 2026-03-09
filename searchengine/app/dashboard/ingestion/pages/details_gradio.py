import gradio as gr
from pipeline_manager import PipelineManager

# Shared pipeline manager
pipeline_mgr = PipelineManager()

def configure_kafka(topic, broker):
    node_id = pipeline_mgr.add_node("kafka-source", {"topic": topic, "broker": broker})
    return f"Configured Kafka Source (ID: {node_id})"

def get_preview(node_id):
    # Simulated data preview
    return [[1, "Alice", 30], [2, "Bob", 25]], ["ID", "Name", "Age"]

def get_logs():
    return "\n".join(pipeline_mgr.get_state()["logs"])

with gr.Blocks() as gradio_app:
    gr.Markdown("### Details Panel")
    with gr.Tabs():
        with gr.TabItem("Configuration"):
            with gr.Row():
                with gr.Column():
                    kafka_topic = gr.Textbox(label="Kafka Topic", value="my-topic")
                    kafka_broker = gr.Textbox(label="Broker URL", value="localhost:9092")
                    config_output = gr.Textbox(label="Configuration Status")
                    gr.Button("Save Configuration").click(
                        configure_kafka,
                        inputs=[kafka_topic, kafka_broker],
                        outputs=config_output
                    )
        with gr.TabItem("Preview"):
            node_id_input = gr.Textbox(label="Node ID", placeholder="e.g., node-1")
            preview_output = gr.Dataframe(label="Data Preview")
            gr.Button("Get Preview").click(
                get_preview,
                inputs=node_id_input,
                outputs=preview_output
            )
        with gr.TabItem("Logs"):
            logs_output = gr.Textbox(label="Pipeline Logs", lines=10)
            gr.Button("Refresh Logs").click(
                get_logs,
                outputs=logs_output
            )

if __name__ == '__main__':
    gradio_app.launch(server_port=7860, share=False)