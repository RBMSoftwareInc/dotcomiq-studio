import time
import random
from typing import Dict, List
import pandas as pd

class PipelineManager:
    def __init__(self):
        self.state = {
            "nodes": [],  # List of pipeline nodes (e.g., Source, Transform)
            "edges": [],  # Connections between nodes
            "metrics": {},  # Metrics per node (e.g., records processed)
            "logs": [],  # Pipeline logs
            "status": "Idle",  # Overall status
            "progress": 0,  # Overall progress (0-100)
            "ai_suggestions": [],  # AI-driven insights
        }
        self.start_time = None

    def add_node(self, node_type: str, config: Dict) -> str:
        node_id = f"node-{len(self.state['nodes']) + 1}"
        node = {
            "id": node_id,
            "type": node_type,
            "label": node_type.replace("-", " ").title(),
            "config": config,
            "status": "Idle",
        }
        self.state["nodes"].append(node)
        self.state["metrics"][node_id] = {
            "record_count": 0,
            "throughput": 0,
            "elapsed_time": 0,
            "error_rate": 0,
            "time_series": [],
        }
        self.state["logs"].append(f"[{time.strftime('%H:%M:%S')}] Added {node['label']}")
        return node_id

    def connect_nodes(self, source_id: str, target_id: str):
        self.state["edges"].append({"source": source_id, "target": target_id})
        self.state["logs"].append(f"[{time.strftime('%H:%M:%S')}] Connected {source_id} to {target_id}")

    def start_pipeline(self):
        if not self.state["nodes"]:
            raise ValueError("No nodes in the pipeline.")
        self.start_time = time.time()
        self.state["status"] = "Running"
        self.state["progress"] = 0
        self.state["logs"].append(f"[{time.strftime('%H:%M:%S')}] Pipeline Started")

        total_records = len(self.state["nodes"]) * 1000
        processed_records = 0

        for node in self.state["nodes"]:
            node_id = node["id"]
            node["status"] = "Running"
            phase_start = time.time()

            # Simulate processing
            time.sleep(1)
            records_per_phase = 1000
            processed_records += records_per_phase
            error_rate = random.uniform(0, 5)

            # Update metrics
            self.state["metrics"][node_id]["record_count"] += records_per_phase
            self.state["metrics"][node_id]["throughput"] = records_per_phase
            phase_duration = int(time.time() - phase_start)
            self.state["metrics"][node_id]["elapsed_time"] = phase_duration
            self.state["metrics"][node_id]["error_rate"] = error_rate
            self.state["metrics"][node_id]["time_series"].append({
                "Time": time.strftime('%H:%M:%S'),
                "Records": self.state["metrics"][node_id]["record_count"],
                "ErrorRate": error_rate,
            })

            node["status"] = "Completed"
            self.state["logs"].append(
                f"[{time.strftime('%H:%M:%S')}] {node['label']} Processed (Duration: {phase_duration}s)"
            )

            # AI Suggestions
            if error_rate > 3:
                self.state["ai_suggestions"].append(
                    f"⚠️ High error rate ({error_rate:.1f}%) in {node['label']}. Check data quality or configuration."
                )
            self.state["progress"] = (processed_records / total_records) * 100

        total_duration = int(time.time() - self.start_time)
        self.state["status"] = "Completed"
        self.state["logs"].append(
            f"[{time.strftime('%H:%M:%S')}] Pipeline Completed (Total Duration: {total_duration}s)"
        )
        self.state["ai_suggestions"].append(f"✅ Pipeline completed in {total_duration}s.")

    def get_state(self) -> Dict:
        return self.state

    def get_metrics_df(self, node_id: str) -> pd.DataFrame:
        time_series = self.state["metrics"].get(node_id, {}).get("time_series", [])
        if time_series:
            return pd.DataFrame(time_series)
        return pd.DataFrame(columns=["Time", "Records", "ErrorRate"])