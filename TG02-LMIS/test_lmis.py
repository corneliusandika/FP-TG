import random
import unittest
from itertools import combinations

from lmis import analyze, build_solution_tree, build_tree, parse_sequence, solve


def reference_length(values, direction, strict):
    arr = values if direction == "increasing" else [-v for v in values]
    n = len(arr)
    dp = [1] * n
    for i in range(n):
        for j in range(i):
            if (arr[j] < arr[i] if strict else arr[j] <= arr[i]):
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp) if dp else 0


def assert_valid(test: unittest.TestCase, result, direction, strict):
    values = result.values
    indices = result.indices
    test.assertEqual(len(indices), len(result.subsequence))
    test.assertEqual(result.total, sum(result.subsequence))
    for pos, index in enumerate(indices):
        test.assertEqual(values[index], result.subsequence[pos])
        if pos == 0:
            continue
        test.assertLess(indices[pos - 1], index)
        first = values[indices[pos - 1]] if direction == "increasing" else -values[indices[pos - 1]]
        second = values[index] if direction == "increasing" else -values[index]
        if strict:
            test.assertLess(first, second)
        else:
            test.assertLessEqual(first, second)


class LmisTest(unittest.TestCase):
    def test_slide_example(self):
        result = solve([4, 1, 13, 7, 0, 2, 8, 11, 3])
        self.assertEqual(result.length, 4)
        self.assertEqual(len(result.subsequence), 4)
        assert_valid(self, result, "increasing", True)

    def test_all_equal_strict_and_non_strict(self):
        strict_result = solve([5, 5, 5, 5])
        self.assertEqual(strict_result.length, 1)

        loose_result = solve([5, 5, 5, 5], strict=False)
        self.assertEqual(loose_result.length, 4)
        self.assertEqual(loose_result.subsequence, [5, 5, 5, 5])

    def test_decreasing_direction(self):
        result = solve([3, 9, 2, 8, 1, 7], direction="decreasing")
        self.assertEqual(result.length, 3)
        assert_valid(self, result, "decreasing", True)

    def test_negative_values(self):
        result = solve([-5, -2, -9, 0, -1, 4])
        self.assertEqual(result.length, 4)
        assert_valid(self, result, "increasing", True)

    def test_single_value(self):
        result = solve([42])
        self.assertEqual(result.subsequence, [42])
        self.assertEqual(result.length, 1)

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            solve([])

    def test_random_sequences_match_reference(self):
        rng = random.Random(2026)
        for _ in range(80):
            length = rng.randint(1, 14)
            values = [rng.randint(-9, 9) for _ in range(length)]
            for direction in ("increasing", "decreasing"):
                for strict in (True, False):
                    expected = reference_length(values, direction, strict)
                    for method in ("dp", "patience"):
                        result = solve(values, method=method, direction=direction, strict=strict)
                        self.assertEqual(
                            result.length,
                            expected,
                            msg=f"{method} {direction} strict={strict} values={values}",
                        )
                        assert_valid(self, result, direction, strict)

    def test_methods_agree(self):
        rng = random.Random(7)
        for _ in range(40):
            values = [rng.randint(-20, 20) for _ in range(rng.randint(1, 20))]
            dp_result = solve(values, method="dp")
            patience_result = solve(values, method="patience")
            self.assertEqual(dp_result.length, patience_result.length)
            assert_valid(self, dp_result, "increasing", True)
            assert_valid(self, patience_result, "increasing", True)

    def test_slide_has_four_answers(self):
        values = [4, 1, 13, 7, 0, 2, 8, 11, 3]
        analysis = analyze(values)
        answers = [[values[i] for i in path] for path in analysis.solutions]
        self.assertEqual(
            answers, [[4, 7, 8, 11], [1, 7, 8, 11], [1, 2, 8, 11], [0, 2, 8, 11]]
        )
        self.assertEqual(analysis.solution_count, 4)

    def test_slide_tree_first_level(self):
        values = [4, 1, 13, 7, 0, 2, 8, 11, 3]
        nodes = build_tree(values)
        first = [values[nodes[c].index] for c in nodes[0].children]
        self.assertEqual(first, values)
        four = nodes[nodes[0].children[0]]
        self.assertEqual([values[nodes[c].index] for c in four.children], [13, 7, 8, 11])

    def test_analysis_matches_brute_force(self):
        rng = random.Random(11)
        for _ in range(60):
            values = [rng.randint(-4, 4) for _ in range(rng.randint(1, 9))]
            for direction in ("increasing", "decreasing"):
                for strict in (True, False):
                    sign = 1 if direction == "increasing" else -1
                    valid = [
                        list(path)
                        for size in range(1, len(values) + 1)
                        for path in combinations(range(len(values)), size)
                        if all(
                            sign * values[a] < sign * values[b]
                            or (not strict and values[a] == values[b])
                            for a, b in zip(path, path[1:])
                        )
                    ]
                    longest = max(map(len, valid))
                    best = [path for path in valid if len(path) == longest]
                    analysis = analyze(values, direction, strict, limit=10_000)
                    self.assertEqual(analysis.solutions, best)
                    self.assertEqual(analysis.solution_count, len(best))
                    self.assertEqual(analysis.subsequence_count, len(valid))
                    nodes = build_tree(values, direction, strict)
                    self.assertEqual(len(nodes) - 1, len(valid))
                    leaves = [n for n in build_solution_tree(best) if not n.children]
                    self.assertEqual(len(leaves), len(best))

    def test_analysis_limit(self):
        analysis = analyze([1, 1, 2, 2] * 10, strict=True, limit=5)
        self.assertEqual(len(analysis.solutions), 5)
        self.assertGreater(analysis.solution_count, 5)

    def test_parse_sequence(self):
        self.assertEqual(parse_sequence("4, 1, 13;7  0"), [4, 1, 13, 7, 0])
        with self.assertRaises(ValueError):
            parse_sequence("   ")
        with self.assertRaises(ValueError):
            parse_sequence("1, dua, 3")


if __name__ == "__main__":
    unittest.main(verbosity=2)
