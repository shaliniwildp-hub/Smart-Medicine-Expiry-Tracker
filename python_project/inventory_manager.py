import json
import os
from datetime import date

from medicine import Medicine
from bfs_search import BFSMedicineSearch


class InventoryManager:

    def __init__(self, data_file="medicines.json"):
        self.data_file = data_file
        self.medicines = []
        self.next_id = 1

        self.load_medicines()

    # Load medicines from JSON file
    def load_medicines(self):

        if not os.path.exists(self.data_file):
            return

        with open(self.data_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        self.medicines = [
            Medicine.from_dict(item)
            for item in data.get("medicines", [])
        ]

        highest_id = max(
            (m.id for m in self.medicines),
            default=0
        )

        self.next_id = max(
            int(data.get("next_id", 1)),
            highest_id + 1
        )

    # Save medicines to JSON file
    def save_medicines(self):

        data = {
            "next_id": self.next_id,
            "medicines": [
                medicine.to_dict()
                for medicine in self.medicines
            ]
        }

        temporary_file = self.data_file + ".tmp"

        with open(temporary_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        os.replace(temporary_file, self.data_file)

    # Add a new medicine
    def add_medicine(self, name, uses, quantity, expiry_date):

        name = name.strip()
        uses = uses.strip()
        quantity = int(quantity)

        if not name or not uses:
            raise ValueError("Enter medicine name and uses.")

        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")

        date.fromisoformat(expiry_date)

        medicine = Medicine(
            self.next_id,
            name,
            uses,
            quantity,
            expiry_date
        )

        self.medicines.append(medicine)

        self.next_id += 1

        self.save_medicines()

        return medicine

    # Find medicine using ID
    def find_by_id(self, medicine_id):

        for medicine in self.medicines:

            if medicine.id == int(medicine_id):
                return medicine

        return None

    # Update medicine details
    def update_medicine(
        self, medicine_id, name, uses, quantity, expiry_date
    ):

        medicine = self.find_by_id(medicine_id)

        if medicine is None:
            raise ValueError("Medicine not found.")

        name = name.strip()
        uses = uses.strip()
        quantity = int(quantity)

        if not name or not uses:
            raise ValueError("Enter medicine name and uses.")

        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")

        medicine.name = name
        medicine.uses = uses
        medicine.quantity = quantity
        medicine.expiry_date = date.fromisoformat(expiry_date)

        self.save_medicines()

    # Delete medicine
    def delete_medicine(self, medicine_id):

        medicine = self.find_by_id(medicine_id)

        if medicine is None:
            raise ValueError("Medicine not found.")

        self.medicines.remove(medicine)

        self.save_medicines()

    # Sell tablets
    def sell_medicine(self, medicine_id, count):

        medicine = self.find_by_id(medicine_id)

        if medicine is None:
            raise ValueError("Medicine not found.")

        if medicine.remaining_days() < 0:
            raise ValueError("Cannot sell expired medicine.")

        if count <= 0:
            raise ValueError("Enter a quantity greater than zero.")

        if count > medicine.quantity:
            raise ValueError("Not enough tablets in stock.")

        medicine.quantity -= count

        self.save_medicines()

        return medicine

    # Search medicines using BFS
    def search_medicines_bfs(self, search_text):

        return BFSMedicineSearch.search(
            self.medicines,
            search_text
        )

    # Sort complete inventory by expiry date
    def get_sorted_medicines(self, medicines=None):

        source = self.medicines if medicines is None else medicines

        return sorted(
            source,
            key=lambda m: (
                m.expiry_date
                if isinstance(m.expiry_date, date)
                else date.fromisoformat(m.expiry_date),
                m.name.casefold(),
                m.id
            )
        )

    # Calculate total stock
    def total_stock(self):

        return sum(m.quantity for m in self.medicines)

    # Count expired medicines
    def expired_count(self):

        return sum(
            1 for m in self.medicines
            if m.remaining_days() < 0
        )

    # Count medicines expiring within 7 days
    def expiring_soon_count(self):

        return sum(
            1 for m in self.medicines
            if 0 <= m.remaining_days() <= 7
        )