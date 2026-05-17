from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def get_unique_destination_path(destination_dir: Path, file_name: str) -> Path:
	target_path = destination_dir / file_name

	if not target_path.exists():
		return target_path

	stem = Path(file_name).stem
	suffix = Path(file_name).suffix
	counter = 1

	while True:
		candidate = destination_dir / f"{stem}_{counter}{suffix}"
		if not candidate.exists():
			return candidate
		counter += 1


def copy_and_sort_files(source_dir: Path, destination_dir: Path, skip_dir: Path) -> None:
	"""Recursively copy files from source_dir to destination_dir grouped by extension."""
	try:
		items = list(source_dir.iterdir())
	except OSError as error:
		print(f"Cannot read directory '{source_dir}': {error}", file=sys.stderr)
		return

	for item in items:
		try:
			if item.resolve() == skip_dir:
				continue

			if item.is_dir():
				copy_and_sort_files(item, destination_dir, skip_dir)
				continue

			if item.is_file():
				extension = item.suffix.lower().lstrip(".") or "no_extension"
				target_dir = destination_dir / extension

				try:
					target_dir.mkdir(parents=True, exist_ok=True)
				except OSError as error:
					print(f"Cannot create directory '{target_dir}': {error}", file=sys.stderr)
					continue

				destination_file = get_unique_destination_path(target_dir, item.name)

				try:
					shutil.copy2(item, destination_file)
				except OSError as error:
					print(f"Cannot copy '{item}' to '{destination_file}': {error}", file=sys.stderr)
		except OSError as error:
			print(f"Cannot process '{item}': {error}", file=sys.stderr)


def parse_arguments() -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		description=(
			"Recursively copy files from source directory to destination directory "
			"and sort them by extension."
		)
	)
	parser.add_argument("source", nargs="?", help="Path to source directory")
	parser.add_argument(
		"destination",
		nargs="?",
		default="dist",
		help="Path to destination directory (default: dist)",
	)
	return parser.parse_args()


def main() -> int:
	args = parse_arguments()

	if not args.source:
		user_source = input("What do you want to copy? Enter source directory path: ").strip()
		if not user_source:
			print("Source directory path is required.", file=sys.stderr)
			return 1
		args.source = user_source

	if args.destination == "dist" and len(sys.argv) < 3:
		user_destination = input("Where to copy files? Press Enter to use 'dist': ").strip()
		if user_destination:
			args.destination = user_destination

	source_dir = Path(args.source).resolve()
	destination_dir = Path(args.destination).resolve()

	if not source_dir.exists() or not source_dir.is_dir():
		print(f"Source directory does not exist or is not a directory: '{source_dir}'", file=sys.stderr)
		return 1

	try:
		destination_dir.mkdir(parents=True, exist_ok=True)
	except OSError as error:
		print(f"Cannot create destination directory '{destination_dir}': {error}", file=sys.stderr)
		return 1

	copy_and_sort_files(source_dir, destination_dir, destination_dir)
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
