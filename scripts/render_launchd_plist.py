import argparse
from textwrap import dedent


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--working-dir", required=True)
    parser.add_argument("--uvicorn", required=True)
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", required=True)
    parser.add_argument("--stdout-log", required=True)
    parser.add_argument("--stderr-log", required=True)
    args = parser.parse_args()

    content = dedent(
        f"""\
        <?xml version=\"1.0\" encoding=\"UTF-8\"?>
        <!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">
        <plist version=\"1.0\">
          <dict>
            <key>Label</key>
            <string>{args.label}</string>
            <key>ProgramArguments</key>
            <array>
              <string>{args.uvicorn}</string>
              <string>app.main:app</string>
              <string>--host</string>
              <string>{args.host}</string>
              <string>--port</string>
              <string>{args.port}</string>
            </array>
            <key>WorkingDirectory</key>
            <string>{args.working_dir}</string>
            <key>EnvironmentVariables</key>
            <dict>
              <key>PATH</key>
              <string>/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin</string>
              <key>PYTHONUNBUFFERED</key>
              <string>1</string>
            </dict>
            <key>RunAtLoad</key>
            <true/>
            <key>KeepAlive</key>
            <true/>
            <key>StandardOutPath</key>
            <string>{args.stdout_log}</string>
            <key>StandardErrorPath</key>
            <string>{args.stderr_log}</string>
          </dict>
        </plist>
        """
    )

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(content)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
