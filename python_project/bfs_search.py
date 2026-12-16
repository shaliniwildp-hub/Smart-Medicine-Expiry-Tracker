from collections import deque


class BFSMedicineSearch:

    ROOT = "INVENTORY"

    @staticmethod
    def search(medicines, search_text):

        search_text = search_text.strip().casefold()

        if not search_text:
            return list(medicines)

        # Create inventory graph
        graph = {BFSMedicineSearch.ROOT: []}

        for medicine in medicines:

            name_key = medicine.name.casefold()

            if name_key not in graph:
                graph[name_key] = []
                graph[BFSMedicineSearch.ROOT].append(name_key)

            batch_node = f"batch:{medicine.id}"

            graph[name_key].append(batch_node)
            graph[batch_node] = []

        # BFS traversal
        queue = deque([BFSMedicineSearch.ROOT])

        visited = set()
        matching_ids = set()

        while queue:

            node = queue.popleft()

            if node in visited:
                continue

            visited.add(node)

            # Visit medicine name nodes
            if node == BFSMedicineSearch.ROOT:
                for neighbour in graph[node]:
                    queue.append(neighbour)

            elif node.startswith("batch:"):
                medicine_id = int(node.split(":")[1])
                matching_ids.add(medicine_id)

            else:
                # Only visit batches if medicine name matches
                if search_text in node:
                    for neighbour in graph[node]:
                        queue.append(neighbour)

        # Return matching medicine batches
        return [
            medicine for medicine in medicines
            if medicine.id in matching_ids
        ]