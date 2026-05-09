from pathlib import Path
from time import perf_counter

from algos.boyer_moore import boyer_moore_search
from algos.kpm import kmp_search
from algos.rabin_karp import rabin_karp_search


BASE_DIR = Path(__file__).resolve().parent
TEXT_FILES = {
	"text1": BASE_DIR / "texts" / "text1.txt",
	"text2": BASE_DIR / "texts" / "text2.txt",
}

TEST_CASES = {
	"Present in both texts": "даних",
	"Absent in both texts": "__not_present_substring__",
}


def load_text(file_path: Path) -> str:
	for encoding in ("utf-8", "utf-8-sig", "cp1251"):
		try:
			return file_path.read_text(encoding=encoding)
		except UnicodeDecodeError:
			continue
	return file_path.read_text(encoding="utf-8", errors="ignore")


def run_algorithm(algorithm, text: str, pattern: str):
	if not pattern or len(pattern) > len(text):
		return -1, 0.0

	start = perf_counter()
	index = algorithm(text, pattern)
	elapsed = perf_counter() - start
	return index, elapsed


def search_text(text_name: str, text: str, pattern: str):
	results = {}
	for algorithm_name, algorithm in (
		("Boyer-Moore", boyer_moore_search),
		("KMP", kmp_search),
		("Rabin-Karp", rabin_karp_search),
	):
		index, elapsed = run_algorithm(algorithm, text, pattern)
		results[algorithm_name] = {"index": index, "elapsed": elapsed}

	found_algorithms = [name for name, result in results.items() if result["index"] != -1]
	fastest_algorithm = min(results.items(), key=lambda item: item[1]["elapsed"])[0]

	print(f"\n{text_name}:")
	for algorithm_name, result in results.items():
		location = "not found" if result["index"] == -1 else f"found at index {result['index']}"
		print(f"  {algorithm_name:<12} {location:<22} time: {result['elapsed']:.6f}s")

	if found_algorithms:
		print(
			f"  Conclusion: substring was found by {', '.join(found_algorithms)}; "
			f"fastest here was {fastest_algorithm}."
		)
	else:
		print(f"  Conclusion: substring was not found; fastest here was {fastest_algorithm}.")

	return results


def main():
	texts = {name: load_text(path) for name, path in TEXT_FILES.items()}
	case_summaries = {}

	for case_name, pattern in TEST_CASES.items():
		print(f"\n{'=' * 64}")
		print(f"Case: {case_name}")
		print(f"Searching for: {pattern!r}")

		all_results = {name: search_text(name, text, pattern) for name, text in texts.items()}

		total_found = sum(
			1 for results in all_results.values() if any(result["index"] != -1 for result in results.values())
		)
		fastest_overall = min(
			(
				(text_name, algorithm_name, result["elapsed"])
				for text_name, results in all_results.items()
				for algorithm_name, result in results.items()
			),
			key=lambda item: item[2],
		)

		algorithm_totals = {"Boyer-Moore": 0.0, "KMP": 0.0, "Rabin-Karp": 0.0}
		for results in all_results.values():
			for algorithm_name, result in results.items():
				algorithm_totals[algorithm_name] += result["elapsed"]

		algorithm_averages = {
			name: total / len(texts)
			for name, total in algorithm_totals.items()
		}

		print("\nCase conclusion:")
		print(
			f"  The substring was found in {total_found} of {len(texts)} texts. "
			f"Fastest single run: {fastest_overall[1]} on {fastest_overall[0]} ({fastest_overall[2]:.6f}s)."
		)

		case_summaries[case_name] = {
			"found_in_texts": total_found,
			"avg_times": algorithm_averages,
		}

	print(f"\n{'=' * 64}")
	print("Comparison between test cases:")
	for case_name, summary in case_summaries.items():
		print(
			f"  {case_name:<24} found in {summary['found_in_texts']} of {len(texts)} texts"
		)

	for algorithm_name in ("Boyer-Moore", "KMP", "Rabin-Karp"):
		present_avg = case_summaries["Present in both texts"]["avg_times"][algorithm_name]
		absent_avg = case_summaries["Absent in both texts"]["avg_times"][algorithm_name]
		difference = absent_avg - present_avg
		direction = "slower" if difference > 0 else "faster"
		print(
			f"  {algorithm_name:<12} absent-case avg is {abs(difference):.6f}s {direction} "
			f"than present-case avg."
		)


if __name__ == "__main__":
	main()
