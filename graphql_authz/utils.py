from collections.abc import Iterator
from typing import Optional

from graphql import (
    FieldNode,
    FragmentSpreadNode,
    GraphQLResolveInfo,
    InlineFragmentNode,
    SelectionSetNode,
)
from graphql.pyutils import Path


def _fields(
    selection_set: Optional[SelectionSetNode], info: GraphQLResolveInfo
) -> Iterator[FieldNode]:
    """Yield every field in a selection set, flattening fragments."""
    if selection_set is None:
        return
    for selection in selection_set.selections:
        if isinstance(selection, FieldNode):
            yield selection
        elif isinstance(selection, InlineFragmentNode):
            yield from _fields(selection.selection_set, info)
        elif isinstance(selection, FragmentSpreadNode):
            fragment = info.fragments.get(selection.name.value)
            if fragment is not None:
                yield from _fields(fragment.selection_set, info)


def info_to_path(info: GraphQLResolveInfo) -> str:
    """Get the dotted path of the field being resolved, e.g. ``project.members.id``.

    List indexes are dropped and aliases are resolved to the real field names, so
    policies can't be bypassed by aliasing a field.
    """
    keys: list[str] = []
    node: Optional[Path] = info.path
    while node is not None:
        if not isinstance(node.key, int):
            keys.append(node.key)
        node = node.prev
    keys.reverse()

    names: list[str] = []
    selection_sets: list[Optional[SelectionSetNode]] = [info.operation.selection_set]
    for key in keys[:-1]:
        matches = [
            field
            for selection_set in selection_sets
            for field in _fields(selection_set, info)
            if (field.alias.value if field.alias else field.name.value) == key
        ]
        names.append(matches[0].name.value if matches else key)
        selection_sets = [field.selection_set for field in matches]
    names.append(info.field_name)
    return ".".join(names)
