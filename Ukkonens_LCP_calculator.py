import sys

INDENT1 = "    " 
INDENT2 = "        "

class Node:
    def __init__(self, start=-1, end=None):
        self.children = {}              
        self.start = start              
        self.end = end                  
        self.suffix_link = None         
        self.suffix_index = -1          
        self.node_id = None             


class UkkonenSuffixTree:
    def __init__(self, text):
        self.text = text   
        self.root = Node()      
        self.node_count = 1     
        self.root.node_id = 1   
        self.active_node = self.root        
        self.root.suffix_link = self.root   
        self.active_edge = -1            
        self.remainder_length = 0              
        self.remaining_suffixes_in_phase = 0     
        self.global_end = [-1]   
        self.last_created_internal = None   
        self.current_lcp = 0    
        self.suffix_array = []   
        self.lcp_array = []  
        self.runlog = [] 

    def edge_length(self, node):    
        return node.end[0] - node.start + 1 
    
    def walk_down(self, next_node):   
        # Move the active point down an edge when the remainder spans it.  
        if self.remainder_length >= self.edge_length(next_node):     
            self.active_edge += self.edge_length(next_node)     
            self.remainder_length -= self.edge_length(next_node)  
            self.active_node = next_node        
            return True
        return False        



    def new_node(self, start, end, node_type):   
        #Function to insert new node
        self.node_count += 1        
        node = Node(start, end)     
        node.node_id = self.node_count  
        self.runlog.append(f"{INDENT2}Node {node.node_id} created: {node_type} node!") 
        return node 
    
    def get_remainder_string(self, pos): 
        #Helper function added to get remainder of string (Needed for runlog)
        if self.remainder_length == 0: 
            return "EMPTY"
        start = self.active_edge 
        end = self.active_edge + self.remainder_length - 1 
        return f"S[{start+1}...{end+1}]" 
    
    def log_active_node(self, pos): 
        #Another helper function added for the runlog
        remainder = self.get_remainder_string(pos) 
        self.runlog.append(
            f"{INDENT2}Active Node = Node {self.active_node.node_id} "
            f"(suffix link to Node {self.active_node.suffix_link.node_id}); "
            f"Remainder = {remainder}"
        )  

    def extend_tree(self, pos):    
        # Perform one Ukkonen phase, applying the appropriate extension rules.
        self.global_end[0] = pos 
        self.remaining_suffixes_in_phase += 1   
        self.last_created_internal = None  
        phase = pos + 1 
        if phase >= 1: 
            self.runlog.append("")
        start_extension = phase - self.remaining_suffixes_in_phase + 1 

        self.runlog.append(f"Phase {phase} starts from Extn {start_extension}") 

        while self.remaining_suffixes_in_phase > 0:   
            extension_j=pos - self.remaining_suffixes_in_phase + 2 
            
            if self.remainder_length == 0:  
                self.active_edge = pos  
            
            current_char = self.text[self.active_edge]  
            
            # Rule 2 (alternate)
            if current_char not in self.active_node.children: 
                
                self.runlog.append(f"{INDENT1}Extn {extension_j} applies Rule 2 (alternate)") 
                self.log_active_node(pos) 

                leaf = self.new_node(pos, self.global_end, "Leaf")  
                self.active_node.children[current_char] = leaf  
                
                # Connect the previous internal node to the current active node.
                if self.last_created_internal:  
                    self.last_created_internal.suffix_link = self.active_node  
                    self.runlog.append(     
                        f"{INDENT2}Linking Node "
                        f"{self.last_created_internal.node_id} "
                        f"to Node {self.active_node.node_id}"
                    )      
                    self.last_created_internal = None   
            
            else:
                next_node = self.active_node.children[current_char]
                
                if self.walk_down(next_node):
                    continue 
                
                # Rule 3 - Do nothing
                if self.text[next_node.start + self.remainder_length] == self.text[pos]: 
                    
                    self.runlog.append(f"{INDENT1}Extn {extension_j} applies Rule 3") 
                    self.log_active_node(pos) 

                    if self.last_created_internal: 
                        self.last_created_internal.suffix_link = self.active_node 
                        self.runlog.append(
                            f"{INDENT2}Linking Node "
                            f"{self.last_created_internal.node_id} "
                            f"to Node {self.active_node.node_id}"
                        )  
                        self.last_created_internal = None 
                    
                    self.remainder_length += 1 
                    break 
                
                # Rule 2 (regular) 
                
                self.runlog.append(f"{INDENT1}Extn {extension_j} applies Rule 2 (regular)") 
                self.log_active_node(pos) 
                
                split_index = [next_node.start + self.remainder_length - 1] 
                split = self.new_node(next_node.start, split_index, "Internal") 
                
                self.active_node.children[current_char] = split 
                
                leaf = self.new_node(pos, self.global_end, 'Leaf') 
                split.children[self.text[pos]] = leaf 
                
                next_node.start += self.remainder_length 
                split.children[self.text[next_node.start]] = next_node 
                
                # Link consecutive internal nodes created during a phase.
                if self.last_created_internal:  
                    self.last_created_internal.suffix_link = split 
                    self.runlog.append(
                        f"{INDENT2}Linking Node "
                        f"{self.last_created_internal.node_id} "
                        f"to Node {split.node_id}"
                    )     
                self.last_created_internal = split 
            
            self.remaining_suffixes_in_phase -= 1  
            

            
            # Update the active point for the next extension.
            if self.active_node == self.root and self.remainder_length > 0: 
                self.remainder_length -= 1 
                self.active_edge = pos - self.remaining_suffixes_in_phase + 1  
            else:  
                self.active_node = self.active_node.suffix_link 

        if self.last_created_internal:
                self.last_created_internal.suffix_link = self.root 
                self.runlog.append(
                        f"{INDENT2}Linking Node "
                        f"{self.last_created_internal.node_id} "
                        f"to Node {self.root.node_id}"
                    )

    def build_suffix_tree(self): 
        # Build the suffix tree incrementally using Ukkonen's algorithm.
        self.runlog.append("Root Node 1") 
        for i in range(len(self.text)): 
            self.extend_tree(i) 
    


    def dfs(self, node, depth): 
        # Traverse the tree lexicographically to construct the suffix array and LCP array.
        if len(node.children) == 0: 
            node.suffix_index = len(self.text) - depth  
            self.suffix_array.append(node.suffix_index) 
            if len(self.suffix_array) == 1: 
                self.lcp_array.append(0) 
            else:
                self.lcp_array.append(self.current_lcp) 
            return
        first_child = True 
        for char in sorted(node.children): 
            child = node.children[char] 
            extra_depth = self.edge_length(child)
            previous_lcp = self.current_lcp 
            if not first_child: 
                self.current_lcp = depth 
            self.dfs(child, depth + extra_depth) 
            first_child = False 
            self.current_lcp = previous_lcp  


    def write_runlog(self): 
        #Function which writes the runlog
        with open("runlog_Ukkonen's.txt", "w") as f: 
            for line in self.runlog: 
                f.write(line + "\n") 



def main():
    input_file = sys.argv[1] 
    with open(input_file) as f:  
        text = f.readline().rstrip("\n") 
    text += "$" 
    tree = UkkonenSuffixTree(text) 
    tree.build_suffix_tree() 
    tree.dfs(tree.root, 0) 
    with open("output_Ukkonen's.txt", "w") as f: 
        for value in tree.lcp_array:
            f.write(str(value) + "\n")
    tree.write_runlog() 
    
if __name__ == "__main__":
    main()