"""
Seed script — 60 coding problems (30 Easy, 20 Medium, 10 Hard).

Idempotent: safe to run multiple times.
Uses slug-based IDs so duplicates are skipped automatically.

Usage:
    cd backend
    python seed_coding.py
"""

import asyncio
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.models.coding import CodingQuestion

# ============================================================
# Starter code templates
# ============================================================

_PY = "# Write your solution here\n"
_C  = '#include <stdio.h>\n\nint main() {\n    // Write your solution here\n    return 0;\n}\n'
_CPP = '#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    // Write your solution here\n    return 0;\n}\n'
_JAVA = 'public class Solution {\n    public static void main(String[] args) {\n        // Write your solution here\n    }\n}\n'
_JS  = '// Write your solution here\n'

STARTER = {"python": _PY, "c": _C, "cpp": _CPP, "java": _JAVA, "javascript": _JS}


# ============================================================
# EASY PROBLEMS  (30)
# ============================================================

EASY_PROBLEMS = [
    # --- Arrays ---
    {
        "id": "two-sum",
        "title": "Two Sum",
        "difficulty": "Easy",
        "topic": "Arrays",
        "description": (
            "Given an array of integers `nums` and an integer `target`, "
            "return the indices of the two numbers that add up to `target`.\n\n"
            "Input: First line is n (array size), second line is n integers, "
            "third line is the target.\n"
            "Output: Two space-separated indices (0-based)."
        ),
        "sample_test_cases": [
            {"input": "4\n2 7 11 15\n9",  "expected_output": "0 1"},
            {"input": "3\n3 2 4\n6",       "expected_output": "1 2"},
        ],
        "hidden_test_cases": [
            {"input": "2\n3 3\n6",         "expected_output": "0 1"},
            {"input": "4\n1 2 3 4\n7",     "expected_output": "2 3"},
        ],
        "hints": ["Use a hash map to store seen values.", "One pass is enough."],
        "companies": ["Google", "Amazon", "Microsoft"],
    },
    {
        "id": "max-subarray",
        "title": "Maximum Subarray",
        "difficulty": "Easy",
        "topic": "Arrays",
        "description": (
            "Find the contiguous subarray with the largest sum.\n\n"
            "Input: First line is n, second line is n integers.\n"
            "Output: The maximum subarray sum."
        ),
        "sample_test_cases": [
            {"input": "9\n-2 1 -3 4 -1 2 1 -5 4", "expected_output": "6"},
            {"input": "1\n1",                        "expected_output": "1"},
        ],
        "hidden_test_cases": [
            {"input": "3\n-1 -2 -3",                 "expected_output": "-1"},
            {"input": "5\n5 4 -1 7 8",               "expected_output": "23"},
        ],
        "hints": ["Kadane's algorithm works in O(n).", "Track current and global max."],
        "companies": ["Amazon", "Apple", "LinkedIn"],
    },
    {
        "id": "find-duplicate",
        "title": "Find the Duplicate Number",
        "difficulty": "Easy",
        "topic": "Arrays",
        "description": (
            "Given n+1 integers where each integer is between 1 and n, "
            "find the duplicate without modifying the array.\n\n"
            "Input: First line is n, second line is n+1 integers.\n"
            "Output: The duplicate integer."
        ),
        "sample_test_cases": [
            {"input": "4\n1 3 4 2 2", "expected_output": "2"},
            {"input": "3\n3 1 3 4 2", "expected_output": "3"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1 1",        "expected_output": "1"},
            {"input": "5\n2 5 9 6 9 3 8 9 7 1", "expected_output": "9"},
        ],
        "hints": ["A set can detect duplicates easily.", "Floyd's cycle detection for O(1) space."],
        "companies": ["Facebook", "Amazon"],
    },
    {
        "id": "rotate-array",
        "title": "Rotate Array",
        "difficulty": "Easy",
        "topic": "Arrays",
        "description": (
            "Rotate an array to the right by k steps.\n\n"
            "Input: First line is n, second line is n integers, third line is k.\n"
            "Output: Space-separated rotated array."
        ),
        "sample_test_cases": [
            {"input": "7\n1 2 3 4 5 6 7\n3", "expected_output": "5 6 7 1 2 3 4"},
            {"input": "3\n-1 -100 3\n2",      "expected_output": "3 -1 -100"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1\n0",               "expected_output": "1"},
            {"input": "2\n1 2\n3",             "expected_output": "2 1"},
        ],
        "hints": ["k = k % n avoids unnecessary rotations.", "Reverse the whole array, then reverse each part."],
        "companies": ["Microsoft", "Amazon"],
    },
    # --- Strings ---
    {
        "id": "reverse-string",
        "title": "Reverse a String",
        "difficulty": "Easy",
        "topic": "Strings",
        "description": (
            "Write a function that reverses a string.\n\n"
            "Input: A single string.\n"
            "Output: The reversed string."
        ),
        "sample_test_cases": [
            {"input": "hello",  "expected_output": "olleh"},
            {"input": "Hannah", "expected_output": "hannaH"},
        ],
        "hidden_test_cases": [
            {"input": "abcde",    "expected_output": "edcba"},
            {"input": "racecar",  "expected_output": "racecar"},
        ],
        "hints": ["Python slicing s[::-1] works.", "In-place two-pointer swap."],
        "companies": ["Google", "Apple"],
    },
    {
        "id": "valid-anagram",
        "title": "Valid Anagram",
        "difficulty": "Easy",
        "topic": "Strings",
        "description": (
            "Given two strings s and t, return true if t is an anagram of s.\n\n"
            "Input: Two lines, each a string.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "anagram\nnagaram", "expected_output": "true"},
            {"input": "rat\ncar",         "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": "a\na",             "expected_output": "true"},
            {"input": "ab\nba",           "expected_output": "true"},
        ],
        "hints": ["Sort both strings and compare.", "Use a frequency counter."],
        "companies": ["Amazon", "Uber"],
    },
    {
        "id": "palindrome-check",
        "title": "Valid Palindrome",
        "difficulty": "Easy",
        "topic": "Strings",
        "description": (
            "Check if a phrase is a palindrome considering only alphanumeric characters "
            "and ignoring case.\n\n"
            "Input: A single string.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "A man, a plan, a canal: Panama", "expected_output": "true"},
            {"input": "race a car",                     "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": " ",    "expected_output": "true"},
            {"input": "0P",   "expected_output": "false"},
        ],
        "hints": ["Filter out non-alphanumeric characters first.", "Two-pointer compare."],
        "companies": ["Facebook", "Microsoft"],
    },
    {
        "id": "longest-common-prefix",
        "title": "Longest Common Prefix",
        "difficulty": "Easy",
        "topic": "Strings",
        "description": (
            "Find the longest common prefix among an array of strings.\n\n"
            "Input: First line is n, next n lines are strings.\n"
            "Output: The longest common prefix string, or empty string."
        ),
        "sample_test_cases": [
            {"input": "3\nflower\nflow\nflight", "expected_output": "fl"},
            {"input": "3\ndog\nracecar\ncar",    "expected_output": ""},
        ],
        "hidden_test_cases": [
            {"input": "1\nalone",                "expected_output": "alone"},
            {"input": "2\nab\nab",               "expected_output": "ab"},
        ],
        "hints": ["Compare character by character.", "Sort the array and compare only first and last."],
        "companies": ["Google", "TCS"],
    },
    {
        "id": "count-vowels",
        "title": "Count Vowels",
        "difficulty": "Easy",
        "topic": "Strings",
        "description": (
            "Count the number of vowels in a string (a, e, i, o, u — case-insensitive).\n\n"
            "Input: A single string.\n"
            "Output: Integer count of vowels."
        ),
        "sample_test_cases": [
            {"input": "hello",       "expected_output": "2"},
            {"input": "Programming", "expected_output": "3"},
        ],
        "hidden_test_cases": [
            {"input": "aeiou",  "expected_output": "5"},
            {"input": "rhythm", "expected_output": "0"},
        ],
        "hints": ["Iterate and check membership in {'a','e','i','o','u'}."],
        "companies": ["TCS", "Wipro"],
    },
    # --- Hash Maps ---
    {
        "id": "first-unique-char",
        "title": "First Unique Character in a String",
        "difficulty": "Easy",
        "topic": "Hash Maps",
        "description": (
            "Find the first non-repeating character in a string and return its index. "
            "Return -1 if none exists.\n\n"
            "Input: A single string.\n"
            "Output: The index (0-based), or -1."
        ),
        "sample_test_cases": [
            {"input": "leetcode",  "expected_output": "0"},
            {"input": "loveleet",  "expected_output": "2"},
        ],
        "hidden_test_cases": [
            {"input": "aabb",      "expected_output": "-1"},
            {"input": "z",         "expected_output": "0"},
        ],
        "hints": ["Two-pass: first build frequency map, then find first with count 1."],
        "companies": ["Amazon", "Bloomberg"],
    },
    {
        "id": "contains-duplicate",
        "title": "Contains Duplicate",
        "difficulty": "Easy",
        "topic": "Hash Maps",
        "description": (
            "Return true if any value appears at least twice in the array.\n\n"
            "Input: First line is n, second line is n integers.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "4\n1 2 3 1",     "expected_output": "true"},
            {"input": "4\n1 2 3 4",     "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",            "expected_output": "false"},
            {"input": "3\n1 1 1",        "expected_output": "true"},
        ],
        "hints": ["Use a set; if element already in set, return true."],
        "companies": ["Palantir", "Yahoo"],
    },
    # --- Sorting ---
    {
        "id": "merge-sorted-arrays",
        "title": "Merge Sorted Arrays",
        "difficulty": "Easy",
        "topic": "Sorting",
        "description": (
            "Merge two sorted arrays into one sorted array.\n\n"
            "Input: First line is m (size of first array), second line is m integers, "
            "third line is n, fourth line is n integers.\n"
            "Output: Space-separated merged sorted array."
        ),
        "sample_test_cases": [
            {"input": "3\n1 2 3\n3\n2 5 6",   "expected_output": "1 2 2 3 5 6"},
            {"input": "2\n1 4\n2\n2 3",         "expected_output": "1 2 3 4"},
        ],
        "hidden_test_cases": [
            {"input": "0\n\n3\n1 2 3",           "expected_output": "1 2 3"},
            {"input": "2\n1 2\n0\n",             "expected_output": "1 2"},
        ],
        "hints": ["Two-pointer merge is O(m+n).", "Append remaining elements after one pointer exhausts."],
        "companies": ["Google", "Facebook"],
    },
    {
        "id": "sort-colors",
        "title": "Sort Colors (Dutch National Flag)",
        "difficulty": "Easy",
        "topic": "Sorting",
        "description": (
            "Sort an array containing only 0s, 1s, and 2s in-place in a single pass.\n\n"
            "Input: First line is n, second line is n integers (0, 1, or 2).\n"
            "Output: Space-separated sorted array."
        ),
        "sample_test_cases": [
            {"input": "6\n2 0 2 1 1 0", "expected_output": "0 0 1 1 2 2"},
            {"input": "3\n2 0 1",        "expected_output": "0 1 2"},
        ],
        "hidden_test_cases": [
            {"input": "1\n0",             "expected_output": "0"},
            {"input": "4\n1 1 1 1",       "expected_output": "1 1 1 1"},
        ],
        "hints": ["Use three pointers: low, mid, high.", "Swap based on current element value."],
        "companies": ["Microsoft", "Bloomberg"],
    },
    # --- Searching ---
    {
        "id": "binary-search",
        "title": "Binary Search",
        "difficulty": "Easy",
        "topic": "Searching",
        "description": (
            "Given a sorted array of integers and a target, return the index using binary search. "
            "Return -1 if not found.\n\n"
            "Input: First line is n, second line is n sorted integers, third line is target.\n"
            "Output: Index or -1."
        ),
        "sample_test_cases": [
            {"input": "6\n-1 0 3 5 9 12\n9", "expected_output": "4"},
            {"input": "6\n-1 0 3 5 9 12\n2", "expected_output": "-1"},
        ],
        "hidden_test_cases": [
            {"input": "1\n5\n5",              "expected_output": "0"},
            {"input": "2\n1 3\n3",            "expected_output": "1"},
        ],
        "hints": ["Maintain left and right pointers.", "mid = left + (right - left) // 2 avoids overflow."],
        "companies": ["Amazon", "Apple"],
    },
    {
        "id": "search-insert",
        "title": "Search Insert Position",
        "difficulty": "Easy",
        "topic": "Searching",
        "description": (
            "Return the index where the target is found or where it would be inserted "
            "to keep the sorted order.\n\n"
            "Input: First line is n, second line is n sorted integers, third line is target.\n"
            "Output: Index."
        ),
        "sample_test_cases": [
            {"input": "4\n1 3 5 6\n5", "expected_output": "2"},
            {"input": "4\n1 3 5 6\n2", "expected_output": "1"},
        ],
        "hidden_test_cases": [
            {"input": "4\n1 3 5 6\n7", "expected_output": "4"},
            {"input": "4\n1 3 5 6\n0", "expected_output": "0"},
        ],
        "hints": ["Binary search; when not found, low is the insertion point."],
        "companies": ["Google", "Facebook"],
    },
    # --- Two Pointers ---
    {
        "id": "remove-duplicates-sorted",
        "title": "Remove Duplicates from Sorted Array",
        "difficulty": "Easy",
        "topic": "Two Pointers",
        "description": (
            "Remove duplicates in-place from a sorted array. "
            "Return the length of the unique portion.\n\n"
            "Input: First line is n, second line is n sorted integers.\n"
            "Output: The number of unique elements."
        ),
        "sample_test_cases": [
            {"input": "3\n1 1 2",         "expected_output": "2"},
            {"input": "10\n0 0 1 1 1 2 2 3 3 4", "expected_output": "5"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",             "expected_output": "1"},
            {"input": "2\n1 2",           "expected_output": "2"},
        ],
        "hints": ["Slow pointer tracks the unique-portion end.", "Fast pointer scans ahead."],
        "companies": ["Adobe", "Oracle"],
    },
    {
        "id": "squares-sorted-array",
        "title": "Squares of a Sorted Array",
        "difficulty": "Easy",
        "topic": "Two Pointers",
        "description": (
            "Return the squares of each number in a sorted array, "
            "sorted in non-decreasing order.\n\n"
            "Input: First line is n, second line is n integers (can be negative).\n"
            "Output: Space-separated squared values sorted."
        ),
        "sample_test_cases": [
            {"input": "5\n-4 -1 0 3 10", "expected_output": "0 1 9 16 100"},
            {"input": "5\n-7 -3 2 3 11", "expected_output": "4 9 9 49 121"},
        ],
        "hidden_test_cases": [
            {"input": "1\n0",             "expected_output": "0"},
            {"input": "3\n-2 -1 0",       "expected_output": "0 1 4"},
        ],
        "hints": ["Compare absolute values from both ends.", "Fill result from right to left."],
        "companies": ["Google", "LinkedIn"],
    },
    # --- Sliding Window ---
    {
        "id": "max-avg-subarray",
        "title": "Maximum Average Subarray",
        "difficulty": "Easy",
        "topic": "Sliding Window",
        "description": (
            "Find a contiguous subarray of length k with the maximum average.\n\n"
            "Input: First line is n and k (space-separated), second line is n integers.\n"
            "Output: The maximum average as a float with 5 decimal places."
        ),
        "sample_test_cases": [
            {"input": "5 4\n1 12 -5 -6 50 3", "expected_output": "12.75000"},
            {"input": "4 1\n5 3 1 4",          "expected_output": "5.00000"},
        ],
        "hidden_test_cases": [
            {"input": "3 2\n0 1 0",             "expected_output": "0.50000"},
            {"input": "2 2\n3 3",               "expected_output": "3.00000"},
        ],
        "hints": ["Compute sum of first window, then slide by adding next and removing first element."],
        "companies": ["Amazon", "Adobe"],
    },
    # --- Stack ---
    {
        "id": "valid-parentheses",
        "title": "Valid Parentheses",
        "difficulty": "Easy",
        "topic": "Stack",
        "description": (
            "Determine if a string of brackets is valid (properly opened and closed).\n\n"
            "Input: A single string containing only '(', ')', '{', '}', '[', ']'.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "()",     "expected_output": "true"},
            {"input": "()[]{}", "expected_output": "true"},
            {"input": "(]",     "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": "{[]}",   "expected_output": "true"},
            {"input": "",       "expected_output": "true"},
        ],
        "hints": ["Push opening brackets, pop and check when closing bracket seen."],
        "companies": ["Google", "Amazon", "Facebook"],
    },
    {
        "id": "backspace-compare",
        "title": "Backspace String Compare",
        "difficulty": "Easy",
        "topic": "Stack",
        "description": (
            "Given two strings where '#' represents backspace, "
            "check if the resulting strings are equal.\n\n"
            "Input: Two lines, each a string.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "ab#c\nad#c",   "expected_output": "true"},
            {"input": "ab##\nc#d#",   "expected_output": "true"},
            {"input": "a#c\nb",       "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": "y#fo##f\ny#f#o##f", "expected_output": "true"},
            {"input": "bbbextm\nbbb#extm",  "expected_output": "false"},
        ],
        "hints": ["Simulate with a stack.", "Two-pointer from end for O(1) space."],
        "companies": ["Google", "Amazon"],
    },
    # --- Linked List ---
    {
        "id": "reverse-linked-list",
        "title": "Reverse Linked List",
        "difficulty": "Easy",
        "topic": "Linked List",
        "description": (
            "Given a singly linked list (as a space-separated sequence), "
            "return the reversed sequence.\n\n"
            "Input: First line is n, second line is n integers.\n"
            "Output: Space-separated reversed sequence."
        ),
        "sample_test_cases": [
            {"input": "5\n1 2 3 4 5",  "expected_output": "5 4 3 2 1"},
            {"input": "2\n1 2",         "expected_output": "2 1"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",           "expected_output": "1"},
            {"input": "0\n",            "expected_output": ""},
        ],
        "hints": ["Iterative: three pointers — prev, curr, next."],
        "companies": ["Amazon", "Adobe", "Microsoft"],
    },
    {
        "id": "middle-linked-list",
        "title": "Middle of Linked List",
        "difficulty": "Easy",
        "topic": "Linked List",
        "description": (
            "Find the middle node of a linked list. "
            "If two middles exist, return the second.\n\n"
            "Input: First line is n, second line is n integers.\n"
            "Output: The value at the middle node, followed by remaining values space-separated."
        ),
        "sample_test_cases": [
            {"input": "5\n1 2 3 4 5", "expected_output": "3 4 5"},
            {"input": "6\n1 2 3 4 5 6", "expected_output": "4 5 6"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",           "expected_output": "1"},
            {"input": "2\n1 2",         "expected_output": "2"},
        ],
        "hints": ["Slow and fast pointer: slow moves 1, fast moves 2."],
        "companies": ["Amazon", "Apple"],
    },
    # --- Recursion ---
    {
        "id": "fibonacci",
        "title": "Fibonacci Number",
        "difficulty": "Easy",
        "topic": "Recursion",
        "description": (
            "Return the nth Fibonacci number (0-indexed: F(0)=0, F(1)=1).\n\n"
            "Input: A single integer n.\n"
            "Output: The nth Fibonacci number."
        ),
        "sample_test_cases": [
            {"input": "2",  "expected_output": "1"},
            {"input": "3",  "expected_output": "2"},
            {"input": "4",  "expected_output": "3"},
        ],
        "hidden_test_cases": [
            {"input": "0",  "expected_output": "0"},
            {"input": "10", "expected_output": "55"},
        ],
        "hints": ["Base cases: F(0)=0, F(1)=1.", "Memoize to avoid exponential time."],
        "companies": ["Amazon", "TCS"],
    },
    {
        "id": "power-of-two",
        "title": "Power of Two",
        "difficulty": "Easy",
        "topic": "Recursion",
        "description": (
            "Determine whether an integer n is a power of two.\n\n"
            "Input: A single integer n.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "1",  "expected_output": "true"},
            {"input": "16", "expected_output": "true"},
            {"input": "3",  "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": "0",  "expected_output": "false"},
            {"input": "4",  "expected_output": "true"},
        ],
        "hints": ["n > 0 and (n & (n-1)) == 0 is a clean bit trick.", "Or divide by 2 recursively."],
        "companies": ["Google", "Wipro"],
    },
    # --- Math ---
    {
        "id": "reverse-integer",
        "title": "Reverse Integer",
        "difficulty": "Easy",
        "topic": "Math",
        "description": (
            "Reverse the digits of an integer. Return 0 if the result overflows 32-bit signed range.\n\n"
            "Input: A single integer x.\n"
            "Output: The reversed integer, or 0 on overflow."
        ),
        "sample_test_cases": [
            {"input": "123",  "expected_output": "321"},
            {"input": "-123", "expected_output": "-321"},
            {"input": "120",  "expected_output": "21"},
        ],
        "hidden_test_cases": [
            {"input": "0",    "expected_output": "0"},
            {"input": "1534236469", "expected_output": "0"},
        ],
        "hints": ["Use % 10 to extract last digit.", "Check bounds against 2^31-1 and -2^31."],
        "companies": ["Amazon", "Bloomberg"],
    },
    {
        "id": "palindrome-number",
        "title": "Palindrome Number",
        "difficulty": "Easy",
        "topic": "Math",
        "description": (
            "Determine whether an integer is a palindrome. "
            "Negative numbers are not palindromes.\n\n"
            "Input: A single integer x.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "121",  "expected_output": "true"},
            {"input": "-121", "expected_output": "false"},
            {"input": "10",   "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": "0",    "expected_output": "true"},
            {"input": "1001", "expected_output": "true"},
        ],
        "hints": ["Reverse the second half of the integer and compare.", "No string conversion needed."],
        "companies": ["TCS", "Infosys"],
    },
    # --- Bit Manipulation ---
    {
        "id": "single-number",
        "title": "Single Number",
        "difficulty": "Easy",
        "topic": "Bit Manipulation",
        "description": (
            "Every element appears twice except for one. Find that single element.\n\n"
            "Input: First line is n, second line is n integers.\n"
            "Output: The single element."
        ),
        "sample_test_cases": [
            {"input": "3\n2 2 1",       "expected_output": "1"},
            {"input": "5\n4 1 2 1 2",   "expected_output": "4"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",           "expected_output": "1"},
            {"input": "7\n1 0 1 0 2 2 3", "expected_output": "3"},
        ],
        "hints": ["XOR of all elements gives the single number.", "x ^ x = 0, x ^ 0 = x."],
        "companies": ["Amazon", "Apple", "Adobe"],
    },
    {
        "id": "number-of-1-bits",
        "title": "Number of 1 Bits",
        "difficulty": "Easy",
        "topic": "Bit Manipulation",
        "description": (
            "Return the number of '1' bits in the binary representation of an integer.\n\n"
            "Input: A non-negative integer.\n"
            "Output: Count of 1 bits."
        ),
        "sample_test_cases": [
            {"input": "11",           "expected_output": "3"},
            {"input": "128",          "expected_output": "1"},
        ],
        "hidden_test_cases": [
            {"input": "0",            "expected_output": "0"},
            {"input": "4294967293",   "expected_output": "31"},
        ],
        "hints": ["n & (n-1) clears the lowest set bit.", "bin(n).count('1') is a one-liner in Python."],
        "companies": ["Microsoft", "Apple"],
    },
    # --- Trees ---
    {
        "id": "max-depth-tree",
        "title": "Maximum Depth of Binary Tree",
        "difficulty": "Easy",
        "topic": "Trees",
        "description": (
            "Given a binary tree as level-order input (null = -1), "
            "return its maximum depth.\n\n"
            "Input: First line is n, second line is n integers (-1 = null, level-order).\n"
            "Output: Maximum depth as integer."
        ),
        "sample_test_cases": [
            {"input": "5\n3 9 20 -1 -1 15 7", "expected_output": "3"},
            {"input": "2\n1 -1 2",             "expected_output": "2"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",                  "expected_output": "1"},
            {"input": "0\n",                   "expected_output": "0"},
        ],
        "hints": ["DFS: max depth = 1 + max(left, right).", "BFS level count also works."],
        "companies": ["Amazon", "LinkedIn"],
    },
    {
        "id": "invert-binary-tree",
        "title": "Invert Binary Tree",
        "difficulty": "Easy",
        "topic": "Trees",
        "description": (
            "Invert a binary tree. "
            "Output the level-order traversal after inversion.\n\n"
            "Input: First line is n, second line is n integers (level-order, -1 = null).\n"
            "Output: Space-separated level-order of inverted tree."
        ),
        "sample_test_cases": [
            {"input": "7\n4 2 7 1 3 6 9", "expected_output": "4 7 2 9 6 3 1"},
            {"input": "3\n2 1 3",          "expected_output": "2 3 1"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",              "expected_output": "1"},
            {"input": "0\n",              "expected_output": ""},
        ],
        "hints": ["Swap left and right children recursively.", "BFS queue also works iteratively."],
        "companies": ["Google", "Airbnb"],
    },
]  # end EASY_PROBLEMS


# ============================================================
# MEDIUM PROBLEMS  (20)
# ============================================================

MEDIUM_PROBLEMS = [
    # --- Arrays ---
    {
        "id": "product-except-self",
        "title": "Product of Array Except Self",
        "difficulty": "Medium",
        "topic": "Arrays",
        "description": (
            "Return an array where each element is the product of all other elements. "
            "Do not use division.\n\n"
            "Input: First line is n, second line is n integers.\n"
            "Output: Space-separated result array."
        ),
        "sample_test_cases": [
            {"input": "4\n1 2 3 4",    "expected_output": "24 12 8 6"},
            {"input": "2\n0 0",         "expected_output": "0 0"},
        ],
        "hidden_test_cases": [
            {"input": "4\n-1 1 0 -3",   "expected_output": "0 0 3 0"},
            {"input": "3\n2 3 4",        "expected_output": "12 8 6"},
        ],
        "hints": ["Use prefix products and suffix products.", "O(n) time, O(1) extra space."],
        "companies": ["Amazon", "Facebook", "Microsoft"],
    },
    {
        "id": "3sum",
        "title": "3Sum",
        "difficulty": "Medium",
        "topic": "Arrays",
        "description": (
            "Find all unique triplets that sum to zero.\n\n"
            "Input: First line is n, second line is n integers.\n"
            "Output: Each triplet on a separate line, sorted; or 'none'."
        ),
        "sample_test_cases": [
            {"input": "6\n-1 0 1 2 -1 -4", "expected_output": "-1 -1 2\n-1 0 1"},
            {"input": "3\n0 1 1",            "expected_output": "none"},
        ],
        "hidden_test_cases": [
            {"input": "3\n0 0 0",            "expected_output": "0 0 0"},
            {"input": "4\n-2 0 1 1",         "expected_output": "-2 1 1"},
        ],
        "hints": ["Sort first, then use two pointers for each fixed element."],
        "companies": ["Amazon", "Adobe", "TCS"],
    },
    {
        "id": "container-most-water",
        "title": "Container With Most Water",
        "difficulty": "Medium",
        "topic": "Two Pointers",
        "description": (
            "Find two lines that together with the x-axis contain the most water.\n\n"
            "Input: First line is n, second line is n heights.\n"
            "Output: Maximum water volume."
        ),
        "sample_test_cases": [
            {"input": "9\n1 8 6 2 5 4 8 3 7", "expected_output": "49"},
            {"input": "2\n1 1",                "expected_output": "1"},
        ],
        "hidden_test_cases": [
            {"input": "4\n4 3 2 1",            "expected_output": "4"},
            {"input": "2\n1 100",              "expected_output": "1"},
        ],
        "hints": ["Start pointers at both ends.", "Move the pointer with the smaller height inward."],
        "companies": ["Amazon", "Goldman Sachs"],
    },
    # --- Strings ---
    {
        "id": "longest-substring-no-repeat",
        "title": "Longest Substring Without Repeating Characters",
        "difficulty": "Medium",
        "topic": "Sliding Window",
        "description": (
            "Find the length of the longest substring without repeating characters.\n\n"
            "Input: A single string.\n"
            "Output: Integer length."
        ),
        "sample_test_cases": [
            {"input": "abcabcbb", "expected_output": "3"},
            {"input": "bbbbb",    "expected_output": "1"},
            {"input": "pwwkew",   "expected_output": "3"},
        ],
        "hidden_test_cases": [
            {"input": "",         "expected_output": "0"},
            {"input": "aab",      "expected_output": "2"},
        ],
        "hints": ["Sliding window with a set or hash map.", "Move left pointer when duplicate found."],
        "companies": ["Amazon", "Bloomberg", "Adobe"],
    },
    {
        "id": "group-anagrams",
        "title": "Group Anagrams",
        "difficulty": "Medium",
        "topic": "Hash Maps",
        "description": (
            "Group strings that are anagrams of each other.\n\n"
            "Input: First line is n, next n lines are strings.\n"
            "Output: Groups sorted lexicographically, each group's members "
            "sorted and space-separated, one group per line."
        ),
        "sample_test_cases": [
            {"input": "6\neat\ntea\ntan\nate\nnat\nbat", "expected_output": "ate eat tea\nbat\nant nat tan"},
            {"input": "1\n",                             "expected_output": ""},
        ],
        "hidden_test_cases": [
            {"input": "1\na",                            "expected_output": "a"},
            {"input": "2\nab\nba",                       "expected_output": "ab ba"},
        ],
        "hints": ["Sort each string as key for hash map.", "Sorted character frequency tuple also works."],
        "companies": ["Facebook", "Uber", "Amazon"],
    },
    {
        "id": "longest-palindromic-substring",
        "title": "Longest Palindromic Substring",
        "difficulty": "Medium",
        "topic": "Strings",
        "description": (
            "Return the longest palindromic substring.\n\n"
            "Input: A single string.\n"
            "Output: The longest palindromic substring."
        ),
        "sample_test_cases": [
            {"input": "babad",  "expected_output": "bab"},
            {"input": "cbbd",   "expected_output": "bb"},
        ],
        "hidden_test_cases": [
            {"input": "a",      "expected_output": "a"},
            {"input": "racecar","expected_output": "racecar"},
        ],
        "hints": ["Expand around center for each position.", "Handle odd and even length separately."],
        "companies": ["Amazon", "Microsoft", "Apple"],
    },
    # --- Hash Maps ---
    {
        "id": "top-k-frequent",
        "title": "Top K Frequent Elements",
        "difficulty": "Medium",
        "topic": "Hash Maps",
        "description": (
            "Return the k most frequent elements.\n\n"
            "Input: First line is n and k (space-separated), second line is n integers.\n"
            "Output: Space-separated k most frequent elements (any order)."
        ),
        "sample_test_cases": [
            {"input": "6 2\n1 1 1 2 2 3",  "expected_output": "1 2"},
            {"input": "1 1\n1",             "expected_output": "1"},
        ],
        "hidden_test_cases": [
            {"input": "4 2\n4 1 2 3",       "expected_output": "4 1"},
            {"input": "5 2\n5 3 1 1 3",     "expected_output": "1 3"},
        ],
        "hints": ["Bucket sort by frequency is O(n).", "Heap of size k also works."],
        "companies": ["Amazon", "Yelp"],
    },
    # --- Linked List ---
    {
        "id": "add-two-numbers",
        "title": "Add Two Numbers",
        "difficulty": "Medium",
        "topic": "Linked List",
        "description": (
            "Add two numbers represented as reversed linked lists.\n\n"
            "Input: First line is m and the m digits of list1 (space-separated, least significant first), "
            "second line is n and the n digits of list2.\n"
            "Output: The result list digits space-separated (least significant first)."
        ),
        "sample_test_cases": [
            {"input": "3 2 4 3\n3 5 6 4",  "expected_output": "7 0 8"},
            {"input": "1 0\n1 0",           "expected_output": "0"},
        ],
        "hidden_test_cases": [
            {"input": "1 9\n2 9 9",         "expected_output": "8 0 0 1"},
            {"input": "1 5\n1 5",           "expected_output": "0 1"},
        ],
        "hints": ["Carry-based addition digit by digit.", "Handle different lengths and final carry."],
        "companies": ["Amazon", "Microsoft"],
    },
    {
        "id": "linked-list-cycle",
        "title": "Linked List Cycle II",
        "difficulty": "Medium",
        "topic": "Linked List",
        "description": (
            "Given a sequence and a pos (0-based index where tail connects), "
            "find the index where the cycle begins, or -1.\n\n"
            "Input: First line is n and pos (space-separated), second line is n integers.\n"
            "Output: Index of cycle start, or -1."
        ),
        "sample_test_cases": [
            {"input": "4 1\n3 2 0 -4", "expected_output": "1"},
            {"input": "2 0\n1 2",      "expected_output": "0"},
            {"input": "1 -1\n1",       "expected_output": "-1"},
        ],
        "hidden_test_cases": [
            {"input": "3 -1\n1 2 3",   "expected_output": "-1"},
            {"input": "4 2\n1 2 3 4",  "expected_output": "2"},
        ],
        "hints": ["Floyd's cycle detection gives meeting point.", "Distance from head to cycle start = distance from meeting point."],
        "companies": ["Amazon", "Microsoft"],
    },
    # --- Trees ---
    {
        "id": "validate-bst",
        "title": "Validate Binary Search Tree",
        "difficulty": "Medium",
        "topic": "Trees",
        "description": (
            "Determine if a binary tree is a valid BST.\n\n"
            "Input: First line is n, second line is n integers (level-order, -1 = null).\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "3\n2 1 3",        "expected_output": "true"},
            {"input": "5\n5 1 4 -1 -1 3 6", "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",            "expected_output": "true"},
            {"input": "3\n3 1 5",        "expected_output": "true"},
        ],
        "hints": ["Pass min and max bounds down the recursion.", "In-order traversal should be strictly increasing."],
        "companies": ["Amazon", "Facebook"],
    },
    # --- Graphs ---
    {
        "id": "number-of-islands",
        "title": "Number of Islands",
        "difficulty": "Medium",
        "topic": "Graphs",
        "description": (
            "Count the number of islands in a 2D grid. "
            "An island is a group of '1's connected 4-directionally.\n\n"
            "Input: First line is rows and cols, next rows lines each with cols chars ('1' or '0').\n"
            "Output: Number of islands."
        ),
        "sample_test_cases": [
            {"input": "4 5\n11110\n11010\n11000\n00000", "expected_output": "1"},
            {"input": "4 5\n11000\n11000\n00100\n00011", "expected_output": "3"},
        ],
        "hidden_test_cases": [
            {"input": "1 1\n1",                           "expected_output": "1"},
            {"input": "1 3\n010",                         "expected_output": "1"},
        ],
        "hints": ["DFS/BFS and mark visited cells.", "Flood fill '1' to '0' as you visit."],
        "companies": ["Amazon", "Google", "Facebook"],
    },
    {
        "id": "clone-graph",
        "title": "Clone Graph",
        "difficulty": "Medium",
        "topic": "Graphs",
        "description": (
            "Clone an undirected graph given as adjacency list.\n\n"
            "Input: First line is n (nodes), next n lines are comma-separated neighbor indices (1-based).\n"
            "Output: 'success' (verify by structural equivalence)."
        ),
        "sample_test_cases": [
            {"input": "4\n2,4\n1,3\n2,4\n1,3", "expected_output": "success"},
            {"input": "1\n",                     "expected_output": "success"},
        ],
        "hidden_test_cases": [
            {"input": "0\n",                     "expected_output": "success"},
            {"input": "2\n2\n1",                 "expected_output": "success"},
        ],
        "hints": ["DFS with a visited hash map from original node to cloned node."],
        "companies": ["Facebook", "Google"],
    },
    # --- Greedy ---
    {
        "id": "jump-game",
        "title": "Jump Game",
        "difficulty": "Medium",
        "topic": "Greedy",
        "description": (
            "Given an array where each element is the max jump length, "
            "determine if you can reach the last index.\n\n"
            "Input: First line is n, second line is n integers.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "5\n2 3 1 1 4", "expected_output": "true"},
            {"input": "5\n3 2 1 0 4", "expected_output": "false"},
        ],
        "hidden_test_cases": [
            {"input": "1\n0",          "expected_output": "true"},
            {"input": "2\n1 0",        "expected_output": "true"},
        ],
        "hints": ["Track the maximum reachable index.", "If current index > max reachable, return false."],
        "companies": ["Amazon", "Microsoft"],
    },
    {
        "id": "task-scheduler",
        "title": "Task Scheduler",
        "difficulty": "Medium",
        "topic": "Greedy",
        "description": (
            "Given a list of tasks (letters) and a cooldown n, "
            "return the minimum intervals to complete all tasks.\n\n"
            "Input: First line is k and n (space-separated), second line is k task chars.\n"
            "Output: Minimum time units."
        ),
        "sample_test_cases": [
            {"input": "6 2\nA A A B B B", "expected_output": "8"},
            {"input": "6 0\nA A A B B B", "expected_output": "6"},
        ],
        "hidden_test_cases": [
            {"input": "1 2\nA",            "expected_output": "1"},
            {"input": "4 2\nA A B B",      "expected_output": "5"},
        ],
        "hints": ["Most frequent task drives the formula.", "ceil(max_count - 1) * (n + 1) + count_of_max."],
        "companies": ["Facebook", "Amazon"],
    },
    # --- Sliding Window ---
    {
        "id": "minimum-window-substring",
        "title": "Minimum Window Substring",
        "difficulty": "Medium",
        "topic": "Sliding Window",
        "description": (
            "Return the minimum window in s containing all characters of t.\n\n"
            "Input: Two lines — string s, then string t.\n"
            "Output: The minimum window substring, or empty string."
        ),
        "sample_test_cases": [
            {"input": "ADOBECODEBANC\nABC", "expected_output": "BANC"},
            {"input": "a\na",               "expected_output": "a"},
        ],
        "hidden_test_cases": [
            {"input": "a\nb",               "expected_output": ""},
            {"input": "aa\naa",             "expected_output": "aa"},
        ],
        "hints": ["Expand right pointer, then shrink left pointer when window is valid."],
        "companies": ["Facebook", "Google", "Salesforce"],
    },
    # --- Stack ---
    {
        "id": "daily-temperatures",
        "title": "Daily Temperatures",
        "difficulty": "Medium",
        "topic": "Stack",
        "description": (
            "For each day, find how many days to wait for a warmer temperature. "
            "Output 0 if no future warmer day.\n\n"
            "Input: First line is n, second line is n temperatures.\n"
            "Output: Space-separated wait-days array."
        ),
        "sample_test_cases": [
            {"input": "8\n73 74 75 71 69 72 76 73", "expected_output": "1 1 4 2 1 1 0 0"},
            {"input": "3\n30 40 50",                  "expected_output": "1 1 0"},
        ],
        "hidden_test_cases": [
            {"input": "3\n30 60 90",                  "expected_output": "1 1 0"},
            {"input": "1\n100",                       "expected_output": "0"},
        ],
        "hints": ["Monotonic decreasing stack.", "Store indices, not values."],
        "companies": ["Amazon", "Uber"],
    },
    # --- Dynamic Programming ---
    {
        "id": "coin-change",
        "title": "Coin Change",
        "difficulty": "Medium",
        "topic": "Dynamic Programming",
        "description": (
            "Find the minimum number of coins to make up the amount. "
            "Return -1 if impossible.\n\n"
            "Input: First line is k and amount (space-separated), second line is k coin denominations.\n"
            "Output: Minimum coins or -1."
        ),
        "sample_test_cases": [
            {"input": "3 11\n1 5 6",    "expected_output": "2"},
            {"input": "3 3\n2 5 10",    "expected_output": "-1"},
        ],
        "hidden_test_cases": [
            {"input": "1 0\n1",         "expected_output": "0"},
            {"input": "2 10\n3 5",      "expected_output": "2"},
        ],
        "hints": ["dp[i] = min coins for amount i.", "dp[0] = 0, dp[i] = min(dp[i - coin] + 1) for each coin."],
        "companies": ["Amazon", "Google", "Microsoft"],
    },
    # --- Queue ---
    {
        "id": "sliding-window-maximum",
        "title": "Sliding Window Maximum",
        "difficulty": "Medium",
        "topic": "Queue",
        "description": (
            "Return the maximum value in each sliding window of size k.\n\n"
            "Input: First line is n and k (space-separated), second line is n integers.\n"
            "Output: Space-separated maximums."
        ),
        "sample_test_cases": [
            {"input": "8 3\n1 3 -1 -3 5 3 6 7", "expected_output": "3 3 5 5 6 7"},
            {"input": "4 3\n1 -1\n-1 1",         "expected_output": "1 1"},
        ],
        "hidden_test_cases": [
            {"input": "3 1\n1 3 1",              "expected_output": "1 3 1"},
            {"input": "2 2\n7 2",                "expected_output": "7"},
        ],
        "hints": ["Use a deque storing indices.", "Front of deque is always current window's max."],
        "companies": ["Google", "Amazon"],
    },
    # --- Recursion ---
    {
        "id": "permutations",
        "title": "Permutations",
        "difficulty": "Medium",
        "topic": "Recursion",
        "description": (
            "Return all permutations of a list of distinct integers.\n\n"
            "Input: First line is n, second line is n distinct integers.\n"
            "Output: Each permutation on a separate line, elements space-separated. "
            "Permutations in lexicographic order."
        ),
        "sample_test_cases": [
            {"input": "3\n1 2 3", "expected_output": "1 2 3\n1 3 2\n2 1 3\n2 3 1\n3 1 2\n3 2 1"},
            {"input": "1\n0",     "expected_output": "0"},
        ],
        "hidden_test_cases": [
            {"input": "2\n1 2",   "expected_output": "1 2\n2 1"},
            {"input": "1\n1",     "expected_output": "1"},
        ],
        "hints": ["Swap-based backtracking.", "Insert element at every position recursively."],
        "companies": ["Microsoft", "Amazon"],
    },
]  # end MEDIUM_PROBLEMS


# ============================================================
# HARD PROBLEMS  (10)
# ============================================================

HARD_PROBLEMS = [
    {
        "id": "median-two-sorted-arrays",
        "title": "Median of Two Sorted Arrays",
        "difficulty": "Hard",
        "topic": "Searching",
        "description": (
            "Find the median of two sorted arrays. Time complexity must be O(log(m+n)).\n\n"
            "Input: First line is m and the m integers of array 1, "
            "second line is n and the n integers of array 2.\n"
            "Output: Median as float with 5 decimal places."
        ),
        "sample_test_cases": [
            {"input": "2 1 3\n2 2 4",    "expected_output": "2.50000"},
            {"input": "1 1\n1 3",         "expected_output": "2.00000"},
        ],
        "hidden_test_cases": [
            {"input": "0 \n1 1",          "expected_output": "1.00000"},
            {"input": "3 1 2 3\n3 4 5 6", "expected_output": "3.50000"},
        ],
        "hints": ["Binary search on the smaller array's partition.", "Ensure left halves ≤ right halves across both."],
        "companies": ["Google", "Amazon", "Microsoft"],
    },
    {
        "id": "trapping-rain-water",
        "title": "Trapping Rain Water",
        "difficulty": "Hard",
        "topic": "Two Pointers",
        "description": (
            "Compute how much water can be trapped after rain given an elevation map.\n\n"
            "Input: First line is n, second line is n non-negative integers.\n"
            "Output: Total units of water."
        ),
        "sample_test_cases": [
            {"input": "12\n0 1 0 2 1 0 1 3 2 1 2 1", "expected_output": "6"},
            {"input": "6\n4 2 0 3 2 5",               "expected_output": "9"},
        ],
        "hidden_test_cases": [
            {"input": "1\n0",                          "expected_output": "0"},
            {"input": "4\n3 0 2 0",                    "expected_output": "2"},
        ],
        "hints": ["Two-pointer approach from both ends.", "Track left_max and right_max."],
        "companies": ["Amazon", "Google", "Facebook"],
    },
    {
        "id": "n-queens",
        "title": "N-Queens",
        "difficulty": "Hard",
        "topic": "Recursion",
        "description": (
            "Place n queens on an n×n chessboard so no two queens threaten each other. "
            "Return the number of distinct solutions.\n\n"
            "Input: A single integer n.\n"
            "Output: Number of distinct solutions."
        ),
        "sample_test_cases": [
            {"input": "4",  "expected_output": "2"},
            {"input": "1",  "expected_output": "1"},
        ],
        "hidden_test_cases": [
            {"input": "5",  "expected_output": "10"},
            {"input": "8",  "expected_output": "92"},
        ],
        "hints": ["Backtrack row by row.", "Track col, diagonal, and anti-diagonal sets."],
        "companies": ["Google", "Microsoft"],
    },
    {
        "id": "word-ladder",
        "title": "Word Ladder",
        "difficulty": "Hard",
        "topic": "Graphs",
        "description": (
            "Find the length of the shortest transformation sequence from beginWord to endWord, "
            "changing one letter at a time using words in wordList. Return 0 if impossible.\n\n"
            "Input: First line is beginWord and endWord, second line is the wordList (space-separated).\n"
            "Output: Shortest transformation length or 0."
        ),
        "sample_test_cases": [
            {"input": "hit cog\nhot dot dog lot log cog", "expected_output": "5"},
            {"input": "hit cog\nhot dot dog lot log",      "expected_output": "0"},
        ],
        "hidden_test_cases": [
            {"input": "a c\na b c",                        "expected_output": "2"},
            {"input": "hot dog\nhot",                      "expected_output": "0"},
        ],
        "hints": ["BFS where each node is a word.", "Replace each character with a-z to find neighbors."],
        "companies": ["Amazon", "Facebook", "LinkedIn"],
    },
    {
        "id": "serialize-deserialize-tree",
        "title": "Serialize and Deserialize Binary Tree",
        "difficulty": "Hard",
        "topic": "Trees",
        "description": (
            "Design an algorithm to serialize and deserialize a binary tree to/from string. "
            "Verify round-trip correctness.\n\n"
            "Input: First line is n, second line is n integers (level-order, -1 = null).\n"
            "Output: 'success' if serialize then deserialize reproduces the same level-order."
        ),
        "sample_test_cases": [
            {"input": "5\n1 2 3 -1 -1 4 5", "expected_output": "success"},
            {"input": "0\n",                 "expected_output": "success"},
        ],
        "hidden_test_cases": [
            {"input": "1\n1",                "expected_output": "success"},
            {"input": "3\n1 2 3",            "expected_output": "success"},
        ],
        "hints": ["BFS-based serialization with null markers.", "Level-order is intuitive; pre-order also works."],
        "companies": ["Facebook", "Microsoft"],
    },
    {
        "id": "largest-rectangle-histogram",
        "title": "Largest Rectangle in Histogram",
        "difficulty": "Hard",
        "topic": "Stack",
        "description": (
            "Find the largest rectangle area in a histogram.\n\n"
            "Input: First line is n, second line is n non-negative heights.\n"
            "Output: Maximum area."
        ),
        "sample_test_cases": [
            {"input": "6\n2 1 5 6 2 3", "expected_output": "10"},
            {"input": "2\n2 4",          "expected_output": "4"},
        ],
        "hidden_test_cases": [
            {"input": "1\n0",            "expected_output": "0"},
            {"input": "5\n6 6 6 6 6",   "expected_output": "30"},
        ],
        "hints": ["Monotonic stack tracking indices.", "For each bar, find first shorter bar on left and right."],
        "companies": ["Amazon", "Google"],
    },
    {
        "id": "edit-distance",
        "title": "Edit Distance",
        "difficulty": "Hard",
        "topic": "Dynamic Programming",
        "description": (
            "Return the minimum edit distance (insert, delete, replace) between two strings.\n\n"
            "Input: Two lines, each a string.\n"
            "Output: Minimum edit distance (integer)."
        ),
        "sample_test_cases": [
            {"input": "horse\nros",   "expected_output": "3"},
            {"input": "intention\nexecution", "expected_output": "5"},
        ],
        "hidden_test_cases": [
            {"input": "\n",           "expected_output": "0"},
            {"input": "a\n",          "expected_output": "1"},
        ],
        "hints": ["dp[i][j] = edit distance between s1[:i] and s2[:j].", "Transitions: match, insert, delete, replace."],
        "companies": ["Google", "Microsoft", "Uber"],
    },
    {
        "id": "regular-expression-matching",
        "title": "Regular Expression Matching",
        "difficulty": "Hard",
        "topic": "Dynamic Programming",
        "description": (
            "Implement pattern matching with '.' (any char) and '*' (zero or more preceding char).\n\n"
            "Input: Two lines — string s, then pattern p.\n"
            "Output: true or false."
        ),
        "sample_test_cases": [
            {"input": "aa\na",      "expected_output": "false"},
            {"input": "aa\na*",     "expected_output": "true"},
            {"input": "ab\n.*",     "expected_output": "true"},
        ],
        "hidden_test_cases": [
            {"input": "aab\nc*a*b", "expected_output": "true"},
            {"input": "mississippi\nmis*is*p*.", "expected_output": "false"},
        ],
        "hints": ["dp[i][j] = does s[:i] match p[:j]?", "Handle '*' by looking back two pattern positions."],
        "companies": ["Google", "Facebook", "Amazon"],
    },
    {
        "id": "maximum-profit-k-transactions",
        "title": "Best Time to Buy and Sell Stock IV",
        "difficulty": "Hard",
        "topic": "Dynamic Programming",
        "description": (
            "Find maximum profit with at most k transactions.\n\n"
            "Input: First line is k, second line is n, third line is n prices.\n"
            "Output: Maximum profit."
        ),
        "sample_test_cases": [
            {"input": "2\n6\n3 2 6 5 0 3", "expected_output": "7"},
            {"input": "2\n4\n2 4 1 2",     "expected_output": "3"},
        ],
        "hidden_test_cases": [
            {"input": "0\n3\n1 2 3",        "expected_output": "0"},
            {"input": "1\n5\n7 6 4 3 1",   "expected_output": "0"},
        ],
        "hints": ["When k >= n//2, treat as unlimited transactions.", "dp[k][i] = max profit with k transactions up to day i."],
        "companies": ["Amazon", "Goldman Sachs"],
    },
    {
        "id": "hard-sudoku-solver",
        "title": "Sudoku Solver",
        "difficulty": "Hard",
        "topic": "Recursion",
        "description": (
            "Solve a 9x9 Sudoku puzzle. '.' represents empty cells.\n\n"
            "Input: 9 lines each with 9 characters (digits 1-9 or '.').\n"
            "Output: 9 lines of the solved board."
        ),
        "sample_test_cases": [
            {
                "input": "53..7....\n6..195...\n.98....6.\n8...6...3\n4..8.3..1\n7...2...6\n.6....28.\n...419..5\n....8..79",
                "expected_output": "534678912\n672195348\n198342567\n859761423\n426853791\n713924856\n961537284\n287419635\n345286179",
            }
        ],
        "hidden_test_cases": [
            {
                "input": "8..........\n..36......\n.7..9.2..\n.5...7...\n....457..\n...1...3.\n..1....68\n..85...1.\n.9....4..",
                "expected_output": "812753649\n943682175\n675491283\n154237896\n369845721\n287169534\n521974368\n438526917\n796318452",
            }
        ],
        "hints": ["Backtracking: pick an empty cell, try 1-9, recurse.", "Track row, col, box constraints with sets."],
        "companies": ["Microsoft", "Airbnb"],
    },
]  # end HARD_PROBLEMS


# ============================================================
# Combine all problems
# ============================================================

ALL_PROBLEMS = EASY_PROBLEMS + MEDIUM_PROBLEMS + HARD_PROBLEMS


def _build_record(p: dict) -> dict:
    """Normalise a problem dict to match CodingQuestion fields."""
    return {
        "id": p["id"],
        "title": p["title"],
        "difficulty": p["difficulty"],
        "topic": p["topic"],
        "description": p["description"],
        "company_tags": p.get("companies", []),
        "sample_test_cases": p.get("sample_test_cases", []),
        "hidden_test_cases": p.get("hidden_test_cases", []),
        "hints": p.get("hints", []),
        "starter_code": STARTER,
        "xp_reward": {"Easy": 10, "Medium": 20, "Hard": 40}.get(p["difficulty"], 10),
        "estimated_minutes": {"Easy": 15, "Medium": 30, "Hard": 60}.get(p["difficulty"], 20),
    }


# ============================================================
# Async seed function
# ============================================================

async def seed():
    async with AsyncSessionLocal() as db:
        seeded = 0
        skipped = 0

        for raw in ALL_PROBLEMS:
            rec = _build_record(raw)

            result = await db.execute(
                select(CodingQuestion).where(CodingQuestion.id == rec["id"])
            )
            existing = result.scalar_one_or_none()

            if existing:
                skipped += 1
                print(f"  SKIP    {rec['id']} — already exists")
                continue

            question = CodingQuestion(**rec)
            db.add(question)
            await db.commit()
            seeded += 1
            print(f"  SEEDED  {rec['id']} — {rec['title']} ({rec['difficulty']})")

        total = seeded + skipped
        print(f"\n  Total: {total} problems | Seeded: {seeded} | Skipped: {skipped}")


# ============================================================
# Entry point
# ============================================================

if __name__ == "__main__":
    print("\n=== Seeding 60 Coding Problems ===\n")
    asyncio.run(seed())
    print("\n=== Done ===\n")
