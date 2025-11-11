import os
import string
from collections import defaultdict

import spacy

nlp = spacy.load("en_core_web_sm")

folder_path = r"C:\Users\VOMINO.IR\PycharmProjects\invertedindex\1"
translator = str.maketrans('', '', string.punctuation + '…')
term_info = defaultdict(lambda: {"file_ids": []})
tokens = []

for filename in os.listdir(folder_path):
    # read from file
    if filename.endswith(".txt"):
        with open(os.path.join(folder_path, filename), "r", encoding="utf-8") as file:
            file_id = int(filename.strip(".txt"))
            text = file.read()
            clean_text = text.translate(translator).lower()
            words = clean_text.split()
            doc = nlp(clean_text)
            lemmas = [token.lemma_.lower() for token in doc if token.is_alpha]
    # save the tokens
            for lemma in lemmas:
                if (lemma, file_id) not in tokens:
                    tokens.append((lemma, file_id))
    # save the Inverted Index
            for lemma in lemmas:
                if int(filename.strip(".txt")) not in term_info[lemma]["file_ids"]:
                    term_info[lemma]["file_ids"].append(file_id)

final_list = [(word, len(info["file_ids"]), info["file_ids"]) for word, info in term_info.items()]
final_list.sort(key=lambda x: x[0])
tokens.sort(key=lambda x: x[0])

print('Tokens :')
print()
for lemma, file_id in tokens:
    print(f"{lemma} : {file_id}")
print()

print('The Standard Inverted Index :')
print()
for word, count, file_ids in final_list:
    print(f"{word} : {count} : {file_ids}")
print()

print(f"{'Number of Terms'} : {len(final_list)}")
print()

# save inverted index to a file
output_file = r"C:\Users\VOMINO.IR\PycharmProjects\invertedindex\1\4.txt"

with open(output_file, "w", encoding="utf-8") as f:
    f.write(f"{'The Standard Inverted Index :'}\n")
    for word, count, file_ids in final_list:
        f.write(f"{word} : {count} : {file_ids}\n")
    f.write(f"{'Number of Terms'} : {len(final_list)}")

    class LeafNode:
        def __init__(self, term):
            self.term = term
            self.posting_list = []
            self.next = None

    class BPlusTreeNode:
        def __init__(self, leaf=False):
            self.keys = []
            self.children = []
            self.leaf = leaf
            if leaf:
                self.leaves = []

    class BPlusTree:
        def __init__(self, t=3):
            self.root = BPlusTreeNode(leaf=True)
            self.t = t

        def insert_term(self, term, posting_list):
            node = self.root
            if node.leaf:
                for leaf in node.leaves:
                    if leaf.term == term:
                        leaf.posting_list = posting_list
                        return leaf
                new_leaf = LeafNode(term)
                new_leaf.posting_list = posting_list
                i = 0
                while i < len(node.leaves) and term > node.leaves[i].term:
                    i += 1
                node.leaves.insert(i, new_leaf)
                if i > 0:
                    node.leaves[i - 1].next = new_leaf
                if i < len(node.leaves) - 1:
                    new_leaf.next = node.leaves[i + 1]
                return new_leaf

        def print_leaves(self):
            node = self.root
            if node.leaf:
                for leaf in node.leaves:
                    print(f"Term: {leaf.term}, Posting list: {leaf.posting_list}")

        def search_bplus_tree(self, term):
            node = self.root
            while not node.leaf:
                i = 0
                while i < len(node.keys) and term >= node.keys[i]:
                    i += 1
                node = node.children[i]

            for leaf in node.leaves:
                if leaf.term == term:
                    return leaf.posting_list
            return None

tree = BPlusTree()

for word, count, file_ids in final_list:
    tree.insert_term(word, file_ids)

print('Tree Leaves:')
print()
tree.print_leaves()
print()

term_to_search = input("Enter the word to search: ").strip().lower()

search_list = tree.search_bplus_tree(term_to_search)

if search_list:
    print(f"Term '{term_to_search}' found in files: {search_list}")
else:
    print(f"Term '{term_to_search}' not found.")
