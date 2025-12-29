class ThinkingStripper:
    """
    A stateful stripper to remove <think>...</think> and <thinking>...</thinking> blocks 
    from a stream of text chunks.
    """
    def __init__(self):
        self.in_think_block = False
        self.buffer = ""
        self.current_tag_type = None # 'think' or 'thinking'

    def process(self, chunk: str) -> str:
        """
        Process a chunk of text and return the part that is NOT inside a think block.
        """
        self.buffer += chunk
        
        output = ""
        while self.buffer:
            if not self.in_think_block:
                # Look for start tags
                # We need to be careful. "<thinking>" starts with "<think>".
                # If we see "<think>", we need to check if it's actually "<thinking>".
                
                # Search for the earliest occurrence of either start tag
                # Since <think> is a prefix of <thinking>, finding <think> is enough to start checks
                start_tag_idx = self.buffer.find("<think")
                
                if start_tag_idx != -1:
                    # Potential tag found at start_tag_idx
                    # Check if we have enough chars to decide if it is <think> or <thinking>
                    # <think> is len 7, <thinking> is len 10
                    
                    # If the buffer ends with part of <thinking>, wait for more data
                    # e.g. "... <thinki" -> wait
                    # "... <think" -> wait
                    
                    potential_match = self.buffer[start_tag_idx:]
                    
                    # Case 1: We match <thinking> exactly or more
                    if potential_match.startswith("<thinking>"):
                        output += self.buffer[:start_tag_idx]
                        self.in_think_block = True
                        self.current_tag_type = "thinking"
                        self.buffer = self.buffer[start_tag_idx + len("<thinkingao>"):]
                        continue

                    # Case 2: We match <think> exactly or more (but not <thinking> yet)
                    if potential_match.startswith("<think>"):
                        # It could still be <thinking> if we don't have following chars
                        # e.g. "<think>" followed by "i" -> wait
                        # e.g. "<think>" followed by EOF or something else? 
                        
                        chars_after_think = potential_match[len("<think>"):]
                        
                        # Check if chars_after_think is a prefix of "ing>"
                        # If it is, we need to wait for more data to know if it's <thinking>
                        # e.g. "i", "in", "ing"
                        # If it matches something else (e.g. " is"), it is <think>.
                        # If it is empty, we also wait.
                        
                        target_suffix = "ing>"
                        if target_suffix.startswith(chars_after_think):
                            # It is a prefix (or empty), so it COULD be <thinking>. Wait.
                            output += self.buffer[:start_tag_idx]
                            self.buffer = self.buffer[start_tag_idx:]
                            break
                        else:
                            # It definitely is NOT <thinking> (e.g. "<think> is" -> " is" not prefix of "ing>")
                            # So treat as <think>
                            output += self.buffer[:start_tag_idx]
                            self.in_think_block = True
                            self.current_tag_type = "think"
                            self.buffer = self.buffer[start_tag_idx + len("<think>"):]
                            continue
                    
                    # Case 3: We have a partial match like "<thi" or "<thinki"
                    # But find() found "<think", so we at least have that.
                    # Wait, logic above already handles this via `startswith`.
                    # What if we have `... content <thi`?
                    # `find("<think")` would be -1.
                    pass
                
                # Handle partial tags that don't match full "<think" yet (e.g. "<th")
                # Find last '<'
                last_lt_idx = self.buffer.rfind("<")
                if last_lt_idx != -1:
                    potential_tag = self.buffer[last_lt_idx:]
                    # Check if it could be start of <thinking>
                    if "<thinking>".startswith(potential_tag):
                         # Keep partial tag in buffer
                         output += self.buffer[:last_lt_idx]
                         self.buffer = self.buffer[last_lt_idx:]
                         break
                
                # No tag start found, output everything
                output += self.buffer
                self.buffer = ""
                
            else:
                # We are inside a block. Look for the corresponding end tag.
                # If we detected <thinking>, look for </thinking>.
                # If we detected <think>, look for </think>.
                
                # If for some reason we missed the start tag type (old state?), assume </think> is safer default subset?
                # But here we set self.current_tag_type.
                
                target_end_tag = "</thinking>" if self.current_tag_type == "thinking" else "</think>"
                
                end_tag_idx = self.buffer.find(target_end_tag)
                if end_tag_idx != -1:
                    # Discard everything before and including end tag
                    self.in_think_block = False
                    self.current_tag_type = None
                    self.buffer = self.buffer[end_tag_idx + len(target_end_tag):]
                else:
                    # No end tag found. 
                    # Check for partial end tag
                    last_lt_idx = self.buffer.rfind("<")
                    if last_lt_idx != -1:
                        potential_tag = self.buffer[last_lt_idx:]
                        if target_end_tag.startswith(potential_tag):
                            # Keep partial matching tag
                            self.buffer = self.buffer[last_lt_idx:]
                            break
                    
                    # Still in think block, discard buffer (it's all thought content)
                    self.buffer = ""
        
        return output

    @staticmethod
    def cleanup_orphaned_thoughts(text: str) -> str:
        """
        Removes orphaned thought blocks where the start tag is missing.
        Assumption: If </think> or </thinking> appears without a start tag, 
        everything before it is part of the thought.
        """
        # Check for </think>
        end_tag = "</think>"
        idx = text.find(end_tag)
        if idx != -1:
            # Check if there is a start tag before it
            if "<think" not in text[:idx]:
                # Orphaned end tag. Strip everything before it.
                return text[idx + len(end_tag):]
        
        # Check for </thinking>
        end_tag = "</thinking>"
        idx = text.find(end_tag)
        if idx != -1:
             if "<think" not in text[:idx]:
                return text[idx + len(end_tag):]
                
        return text
