# LCP Calculation with Ukkonen's Suffix Tree

A Python implementation of **Ukkonen's suffix tree construction algorithm**, followed by a depth-first traversal to generate the suffix array and LCP array.

## Overview

The program constructs a suffix tree incrementally using Ukkonen's algorithm. Once the tree has been built, a lexicographic DFS traversal is used to determine the suffix array and calculate the corresponding Longest Common Prefix (LCP) array.

The implementation also generates a run log describing the construction phases, extension rules, node creation, and suffix-link updates.

## Ukkonen's Algorithm

The suffix tree is constructed one character at a time using Ukkonen's online algorithm.

The implementation maintains the standard active-point components:

* **Active node** — the current node in the tree.
* **Active edge** — identifies the edge being traversed.
* **Remainder** — tracks the number of suffixes still requiring processing.
* **Suffix links** — connect internal nodes to the corresponding suffix nodes.

The implementation applies Ukkonen's extension rules:

* **Rule 2 (alternate)** — create a new leaf when the required edge does not exist.
* **Rule 3** — the current character is already present, so the extension ends without creating a new node.
* **Rule 2 (regular)** — split an existing edge and create the required internal node and leaf.

A global end value is used for leaf edges so that their endpoints can be updated efficiently as new characters are added.

## LCP Calculation

After constructing the suffix tree, the tree is traversed using DFS.

Children are visited in lexicographic order, producing suffixes in suffix-array order. The depth of the lowest common ancestor between consecutive suffixes determines their LCP value.

The resulting LCP array has:


LCP[0] = 0


with each subsequent value representing the longest common prefix between adjacent suffixes in lexicographic order.

## Usage

The program accepts a single input file:


python lcp_ukkonen.py <text_file>


The input file should contain the text on its first line.

A terminal `$` character is appended automatically before constructing the suffix tree.

## Output

The program produces two files:

### LCP Array


output_Ukkonen's.txt


Contains one LCP value per line.

### Run Log


runlog_Ukkonen's.txt


Contains details of the Ukkonen construction, including:

* Phase and extension information
* Active-node state
* Applied extension rules
* Node creation
* Suffix-link updates

## Project Structure


lcp-ukkonen/
├── lcp_ukkonen.py
└── README.md


## Key Concepts

* Ukkonen's suffix tree construction
* Active points
* Suffix links
* Implicit/explicit suffix tree structure
* Suffix arrays
* Longest Common Prefix (LCP) arrays
* Depth-first tree traversal
