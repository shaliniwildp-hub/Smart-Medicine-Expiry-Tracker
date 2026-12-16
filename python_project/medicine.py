from datetime import date


class Medicine:

    def __init__(self, medicine_id, name, uses, quantity, expiry_date):
        self.id = int(medicine_id)
        self.name = name.strip()
        self.uses = uses.strip()
        self.quantity = int(quantity)
        self.expiry_date = date.fromisoformat(expiry_date)

    def remaining_days(self):
        return (self.expiry_date - date.today()).days

    def get_status(self):
        days = self.remaining_days()

        if days < 0:
            return "EXPIRED"
        elif days <= 7:
            return "EXPIRING SOON"
        else:
            return "SAFE"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "uses": self.uses,
            "quantity": self.quantity,
            "expiry_date": self.expiry_date.isoformat()
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["id"],
            data["name"],
            data["uses"],
            data["quantity"],
            data["expiry_date"]
        )