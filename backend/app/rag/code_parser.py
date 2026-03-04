from tree_sitter_languages import get_parser
from typing import List, Dict, Any

class CodeParser:
    def __init__(self):
        self.parsers = {
            "python": get_parser("python"),
            "javascript": get_parser("javascript"),
            "typescript": get_parser("typescript"),
            "go": get_parser("go"),
            # Add more as needed
        }

    def parse_file(self, content: str, language: str) -> List[Dict[str, Any]]:
        """
        Parses code content and returns chunks (functions, classes).
        """
        parser = self.parsers.get(language)
        if not parser:
            return [{"type": "file", "content": content, "start_line": 0, "end_line": len(content.splitlines())}]

        tree = parser.parse(bytes(content, "utf8"))
        root_node = tree.root_node
        chunks = []

        # Simple traversal to find functions and classes
        # This is language-specific but for now we look for generic node types
        # or just fallback to chunking by size if structure is complex.
        
        # Enhanced strategy: Walk the tree and extract top-level definitions
        cursor = tree.walk()
        
        # Iterate children of root
        for child in root_node.children:
            if child.type in ["function_definition", "class_definition", "method_definition"]:
                chunks.append({
                    "type": child.type,
                    "name": self._get_node_name(child, content),
                    "content": self._get_node_text(child, content),
                    "start_line": child.start_point[0],
                    "end_line": child.end_point[0]
                })

        if not chunks:
             # Fallback: return whole file as one chunk if no definitions found
             chunks.append({"type": "file", "content": content, "start_line": 0, "end_line": len(content.splitlines())})
        
        return chunks

    def _get_node_text(self, node, full_content: str) -> str:
        lines = full_content.splitlines()
        start = node.start_point[0]
        end = node.end_point[0]
        return "\n".join(lines[start:end+1])

    def _get_node_name(self, node, content: str) -> str:
        # Try to find identifier child
        for child in node.children:
            if child.type == "identifier":
                return self._get_node_text(child, content)
        return "unknown"
