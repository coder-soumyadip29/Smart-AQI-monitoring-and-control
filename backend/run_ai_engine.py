"""Runs the AI engine against Supabase.  Usage: python run_ai_engine.py"""
import time

import config
from ai_engine.engine import AIEngine
from supabase_client import SupabaseClient

if __name__ == "__main__":
    engine = AIEngine(SupabaseClient())
    print(f"[ai] watching {engine.node_id} ... Ctrl+C to stop")
    try:
        while True:
            t0 = time.time()
            try:
                print("[ai]", engine.step())
            except Exception as e:      # keep running through network blips
                print("[ai] error:", e)
            time.sleep(max(0.0, config.UPDATE_INTERVAL_SEC - (time.time() - t0)))
    except KeyboardInterrupt:
        print("\n[ai] stopped")
