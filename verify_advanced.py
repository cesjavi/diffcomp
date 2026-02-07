import os
class MockApp:
    def __init__(self):
        self.flattened_results = None
        self.tree_items = []

    def log_tree_insert(self, parent, text, tags):
        self.tree_items.append((text, tags))
        return "node_id"

    def flatten_results(self, results, prefix=""):
        flat = {
            'left_only': [],
            'right_only': [],
            'diff_files': [],
            'diff_paths': {}
        }
        p = prefix + "/" if prefix else ""
        for f in results['left_only']: flat['left_only'].append(p + f)
        for f in results['right_only']: flat['right_only'].append(p + f)
        for f in results['diff_files']:
            name = p + f
            flat['diff_files'].append(name)
            flat['diff_paths'][name] = {'p1': f, 'p2': f}
        for sub, res in results['subdirs'].items():
            sub_flat = self.flatten_results(res, p + sub)
            flat['left_only'].extend(sub_flat['left_only'])
            flat['right_only'].extend(sub_flat['right_only'])
            flat['diff_files'].extend(sub_flat['diff_files'])
            flat['diff_paths'].update(sub_flat['diff_paths'])
        return flat

    def _populate_tree_recursive(self, results, parent_node, current_path_prefix):
        for sub_name, sub_res in results['subdirs'].items():
            self.log_tree_insert(parent_node, sub_name, ('dir',))
            self._populate_tree_recursive(sub_res, "node_id", sub_name)
        for f in results['diff_files']:
            self.log_tree_insert(parent_node, f, ('modified',))
        for f in results['left_only']:
            self.log_tree_insert(parent_node, f, ('deleted',))
        for f in results['right_only']:
            self.log_tree_insert(parent_node, f, ('added',))

results = {
    'left': 'a', 'right': 'b',
    'left_only': ['del.txt'],
    'right_only': ['add.txt'],
    'diff_files': ['mod.txt'],
    'subdirs': {
        'sub': {
            'left': 'a/sub', 'right': 'b/sub',
            'left_only': [], 'right_only': [], 'diff_files': ['submod.txt'], 'subdirs': {}
        }
    }
}

app = MockApp()
# Test Flatten
flat = app.flatten_results(results)
print("Flattened:", flat['left_only'], flat['right_only'], flat['diff_files'])

# Test Tree
app._populate_tree_recursive(results, "", "")
print("Tree Items:", app.tree_items)
