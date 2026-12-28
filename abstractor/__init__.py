"""Abstractor: give it data without labels, get a tree of groups inside groups, or "nothing here".

    from abstractor import abstract
    tree = abstract(["fire at a warehouse", "blaze at a warehouse", ...])
    print(tree)"""
from .tree import Node, Tree, abstract, kind_of

__all__ = ["abstract", "kind_of", "Tree", "Node"]
__version__ = "1.1"
