import argparse
from pathlib import Path

import httpx


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--out", default="out.wav")
    parser.add_argument("--timeout", type=float, default=600.0)
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")

    with httpx.Client(timeout=args.timeout) as client:
        h = client.get(f"{base_url}/health")
        h.raise_for_status()
        print("/health:", h.json())

        r = client.get(f"{base_url}/ready")
        r.raise_for_status()
        print("/ready:", r.json())

        payload = {
            "model": "qwen3-tts-0.6b",
            "input": "Привет, это smoke test для Voxio.",
            "voice": "default",
            "response_format": "wav",
            "speed": 1.0,
        }
        s = client.post(f"{base_url}/v1/audio/speech", json=payload)
        s.raise_for_status()

    out_path = Path(args.out)
    out_path.write_bytes(s.content)
    print(f"Saved: {out_path.resolve()} ({len(s.content)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
