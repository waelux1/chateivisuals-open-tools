# ChateiVisuals Open Tools

An early-stage, open-source command-line toolkit for video editors using Adobe Premiere Pro and other editing software. This is a standalone utility, not a Premiere extension.

## Available features

- Shift SRT subtitle timestamps forward or backward.
- Detect silent intervals in audio or video and export them as JSON for review.

## Requirements

- Python 3.8 or newer.
- FFmpeg on your PATH for silence detection only.

## Usage

```sh
python3 open_tools.py shift-srt captions.srt shifted.srt --seconds 1.5
python3 open_tools.py detect-silence video.mp4 silence.json --threshold -35 --duration 0.5
```

Import the shifted SRT into your editing application. The silence report lists timestamps in seconds; it does not cut footage or modify the Premiere timeline. Existing output files are not overwritten. Negative subtitle shifts that move a whole cue before zero are rejected.

## Roadmap

Automatic transcription, audio/video synchronization, and timeline integrations are planned, not currently implemented.

## Contributing

Issues and pull requests with reproducible examples and tests are welcome. Do not upload private footage or credentials.

## License

MIT; see LICENSE.
