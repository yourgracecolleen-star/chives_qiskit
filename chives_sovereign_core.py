import sqlite3
import hashlib
import json
from datetime import datetime
from typing import Dict, Any, Tuple

DB_PATH = "chives_master.db"

class SovereignCore:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._initialize_ledger()

    def _initialize_ledger(self) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sovereign_ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                operation TEXT NOT NULL,
                payload_hash TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def verify_parity(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        payload_str = json.dumps(data, sort_keys=True)
        computed_hash = hashlib.sha256(payload_str.encode('utf-8')).hexdigest()
        if not data or "action" not in data:
            return False, "Parity check failed: missing required action field."
        return True, computed_hash

    def execute_operation(self, operation_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        is_valid, validation_result = self.verify_parity(payload)
        if not is_valid:
            status = "REJECTED"
            result_payload = {"error": validation_result}
        else:
            status = "COMMITTED"
            result_payload = {"status": "success", "checksum": validation_result}
        self._log_transaction(operation_name, validation_result, status)
        return {"operation": operation_name, "status": status, "details": result_payload}

    def _log_transaction(self, operation: str, checksum: str, status: str) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO sovereign_ledger (timestamp, operation, payload_hash, status) VALUES (?, ?, ?, ?)",
            (datetime.now().isoformat(), operation, checksum, status)
        )
        conn.commit()
        conn.close()

if __name__ == "__main__":
    core = SovereignCore()
    sample_payload = {"action": "sync_telemetry", "node": "master-quantum-architect-22"}
    outcome = core.execute_operation("telemetry_sync", sample_payload)
    print("Sovereign Execution Outcome:", outcome)
