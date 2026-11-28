#!/usr/bin/env python3
"""Small command-line utilities for video editors. MIT licensed."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

TIMING = re.compile(r'^(\d{2,}:\d{2}:\d{2},\d{3})(\s+-->\s+)(\d{2,}:\d{2}:\d{2},\d{3})([^\r\n]*)$', re.MULTILINE)


def to_ms(value):
    h, m, rest = value.split(':')
    s, ms = rest.split(',')
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def timestamp(value):
    s, ms = divmod(value, 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def shift_srt(source, offset):
    def replace(match):
        start = to_ms(match[1]) + offset
        end = to_ms(match[3]) + offset
        if end <= 0:
            raise ValueError('Offset would move a cue completely before zero; use a smaller negative offset.')
        return timestamp(max(0, start)) + match[2] + timestamp(end) + match[4]
    result, count = TIMING.subn(replace, source)
    if not count:
        raise ValueError('No valid SRT timing lines found.')
    return result


def detect_silence(path, threshold, duration):
    run = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-i', str(path), '-vn', '-af', f'silencedetect=noise={threshold}dB:d={duration}', '-f', 'null', '-'], capture_output=True, text=True)
    if run.returncode:
        raise RuntimeError(run.stderr.strip())
    spans = []
    start = None
    for line in run.stderr.splitlines():
        a = re.search(r'silence_start:\s*(-?\d+(?:\.\d+)?)', line)
        b = re.search(r'silence_end:\s*(-?\d+(?:\.\d+)?)', line)
        if a:
            start = float(a[1])
        if b and start is not None:
            end = float(b[1])
            spans.append({'start_seconds': start, 'end_seconds': end, 'duration_seconds': round(end-start, 6)})
            start = None
    return spans


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    shift = commands.add_parser('shift-srt', help='Shift subtitle timings by a number of seconds')
    shift.add_argument('input', type=Path)
    shift.add_argument('output', type=Path)
    shift.add_argument('--seconds', type=float, required=True)
    silence = commands.add_parser('detect-silence', help='Report silent intervals using FFmpeg')
    silence.add_argument('input', type=Path)
    silence.add_argument('output', type=Path)
    silence.add_argument('--threshold', type=float, default=-35)
    silence.add_argument('--duration', type=float, default=0.5)
    args = parser.parse_args()
    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError('Input and output must be different files.')
        if args.command == 'shift-srt':
            result = shift_srt(args.input.read_text(encoding='utf-8-sig'), round(args.seconds * 1000))
        else:
            if args.duration <= 0 or args.threshold > 0:
                raise ValueError('Duration must be positive and threshold must be <= 0 dB.')
            result = json.dumps(detect_silence(args.input, args.threshold, args.duration), indent=2) + '\n'
        with args.output.open('x', encoding='utf-8') as output:
            output.write(result)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f'Error: {error}\n')


if __name__ == '__main__':
    main()
