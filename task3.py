import random
import timeit
from typing import Callable, Dict, List, Tuple


def insertion_sort(values: List[int]) -> List[int]:
	arr = values.copy()
	for i in range(1, len(arr)):
		key = arr[i]
		j = i - 1
		while j >= 0 and arr[j] > key:
			arr[j + 1] = arr[j]
			j -= 1
		arr[j + 1] = key
	return arr


def merge_sort(values: List[int]) -> List[int]:
	if len(values) <= 1:
		return values.copy()

	mid = len(values) // 2
	left = merge_sort(values[:mid])
	right = merge_sort(values[mid:])
	return merge(left, right)


def merge(left: List[int], right: List[int]) -> List[int]:
	result: List[int] = []
	i = 0
	j = 0

	while i < len(left) and j < len(right):
		if left[i] <= right[j]:
			result.append(left[i])
			i += 1
		else:
			result.append(right[j])
			j += 1

	result.extend(left[i:])
	result.extend(right[j:])
	return result


def timsort(values: List[int]) -> List[int]:
	return sorted(values)


def generate_dataset(kind: str, size: int, rng: random.Random) -> List[int]:
	if kind == "random":
		return [rng.randint(0, size * 10) for _ in range(size)]
	if kind == "sorted":
		return list(range(size))
	if kind == "reverse":
		return list(range(size, 0, -1))
	if kind == "nearly_sorted":
		arr = list(range(size))
		swaps = max(1, size // 50) # 2% випадкових перестановок
		for _ in range(swaps):
			i = rng.randrange(size)
			j = rng.randrange(size)
			arr[i], arr[j] = arr[j], arr[i]
		return arr
	if kind == "few_unique":
		return [rng.randint(0, 20) for _ in range(size)]
	raise ValueError("Невідомий тип набору даних: {0}".format(kind))


def average_time(
	sorter: Callable[[List[int]], List[int]],
	dataset: List[int],
	repeats: int,
) -> float:
	timer = timeit.Timer(lambda: sorter(dataset.copy()))
	total = timer.timeit(number=repeats)
	return total / repeats


def choose_repeats(size: int) -> int:
	if size <= 1000:
		return 5
	if size <= 4000:
		return 3
	return 1


def benchmark_full_matrix() -> Dict[str, Dict[int, Dict[str, float]]]:
	rng = random.Random(42)
	data_kinds = ["random", "sorted", "reverse", "nearly_sorted", "few_unique"]
	sizes = [500, 1000, 2000, 4000, 8000]

	sorters: Dict[str, Callable[[List[int]], List[int]]] = {
		"Insertion": insertion_sort,
		"Merge": merge_sort,
		"Timsort": timsort,
	}

	results: Dict[str, Dict[int, Dict[str, float]]] = {kind: {} for kind in data_kinds}

	for kind in data_kinds:
		for size in sizes:
			dataset = generate_dataset(kind, size, rng)
			expected = sorted(dataset)
			repeats = choose_repeats(size)

			size_results: Dict[str, float] = {}
			for sorter_name, sorter in sorters.items():
				# Перевіряємо коректність один раз для кожної пари набір/алгоритм.
				if sorter(dataset) != expected:
					raise RuntimeError("Помилка сортування для {0} на {1} ({2})".format(sorter_name, kind, size))

				size_results[sorter_name] = average_time(sorter, dataset, repeats)

			results[kind][size] = size_results

	return results


def benchmark_large_random() -> Dict[int, Dict[str, float]]:
	rng = random.Random(7)
	sizes = [10000, 20000, 50000, 100000]
	sorters: Dict[str, Callable[[List[int]], List[int]]] = {
		"Merge": merge_sort,
		"Timsort": timsort,
	}

	results: Dict[int, Dict[str, float]] = {}
	for size in sizes:
		dataset = generate_dataset("random", size, rng)
		repeats = 1

		size_results: Dict[str, float] = {}
		for sorter_name, sorter in sorters.items():
			size_results[sorter_name] = average_time(sorter, dataset, repeats)

		results[size] = size_results

	return results


def print_matrix(results: Dict[str, Dict[int, Dict[str, float]]]) -> None:
	print("\nПорівняння часу (секунди, середнє за запуск):")
	for kind, by_size in results.items():
		print("\nТип даних: {0}".format(kind))
		print("{0:>8} | {1:>12} | {2:>12} | {3:>12}".format("n", "Вставки", "Злиття", "Timsort"))
		print("-" * 54)
		for size in sorted(by_size.keys()):
			row = by_size[size]
			print(
				"{0:8d} | {1:12.6f} | {2:12.6f} | {3:12.6f}".format(
					size, row["Insertion"], row["Merge"], row["Timsort"]
				)
			)


def print_large_random(results: Dict[int, Dict[str, float]]) -> None:
	print("\nВеликі випадкові масиви (секунди):")
	print("{0:>8} | {1:>12} | {2:>12}".format("n", "Злиття", "Timsort"))
	print("-" * 40)
	for size in sorted(results.keys()):
		row = results[size]
		print("{0:8d} | {1:12.6f} | {2:12.6f}".format(size, row["Merge"], row["Timsort"]))


def growth_ratios(values: List[Tuple[int, float]]) -> List[Tuple[int, int, float]]:
	ratios: List[Tuple[int, int, float]] = []
	for i in range(1, len(values)):
		n1, t1 = values[i - 1]
		n2, t2 = values[i]
		ratio = float("inf") if t1 == 0 else t2 / t1
		ratios.append((n1, n2, ratio))
	return ratios


def print_conclusions(
	matrix_results: Dict[str, Dict[int, Dict[str, float]]],
	large_results: Dict[int, Dict[str, float]],
) -> None:
	random_table = matrix_results["random"]
	sizes = sorted(random_table.keys())

	insertion_series = [(n, random_table[n]["Insertion"]) for n in sizes]
	merge_series = [(n, random_table[n]["Merge"]) for n in sizes]
	timsort_series = [(n, random_table[n]["Timsort"]) for n in sizes]

	ins_ratios = growth_ratios(insertion_series)
	merge_ratios = growth_ratios(merge_series)
	timsort_ratios = growth_ratios(timsort_series)

	print("\nЕмпірична перевірка складності (випадкові масиви):")
	print("Коефіцієнти зростання для сортування вставками (коли n збільшується):")
	for n1, n2, ratio in ins_ratios:
		print("  n {0} -> {1}: x{2:.2f}".format(n1, n2, ratio))

	print("Коефіцієнти зростання для сортування злиттям (коли n збільшується):")
	for n1, n2, ratio in merge_ratios:
		print("  n {0} -> {1}: x{2:.2f}".format(n1, n2, ratio))

	print("Коефіцієнти зростання для Timsort (коли n збільшується):")
	for n1, n2, ratio in timsort_ratios:
		print("  n {0} -> {1}: x{2:.2f}".format(n1, n2, ratio))


	fastest_large = []
	for size in sorted(large_results.keys()):
		row = large_results[size]
		fastest_name = min(row.items(), key=lambda item: item[1])[0]
		fastest_large.append((size, fastest_name, row[fastest_name]))

	print("\nНайшвидший алгоритм на великих випадкових масивах:")
	for size, name, t in fastest_large:
		print("  n={0}: {1} ({2:.6f} s)".format(size, name, t))


def main() -> None:
	matrix_results = benchmark_full_matrix()
	large_results = benchmark_large_random()
	print_matrix(matrix_results)
	print_large_random(large_results)
	print_conclusions(matrix_results, large_results)

	print("\nВисновки:")
	print("1. Сортування вставками конкурентне лише на малих або майже відсортованих наборах, але швидко погіршується зі зростанням n (квадратична тенденція).")
	print("2. Сортування злиттям масштабується значно краще за сортування вставками на великих випадкових і зворотно відсортованих масивах (поведінка близька до n log n).")
	print("3. Вбудований Timsort у Python стабільно найшвидший у більшості випадків, особливо на відсортованих і майже відсортованих даних.")
	print("4. Головна причина: Timsort поєднує ідеї сортування вставками (добре для коротких серій) і стратегію злиття (добра асимптотика).")
	print("5. Вимірювання на великих масивах підтверджують, чому на практиці зазвичай використовують вбудоване сортування, а не ручні реалізації.")


if __name__ == "__main__":
	main()
