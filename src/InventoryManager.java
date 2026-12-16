import java.io.*;
import java.time.LocalDate;
import java.util.*;

public class InventoryManager {

    private ArrayList<Medicine> medicines;

    private final String FILE_NAME = "medicines.dat";

    // Constructor
    public InventoryManager() {

        medicines = loadMedicines();

        if (medicines.isEmpty()) {
            addSampleData();
        }
    }

    // Get all medicines
    public ArrayList<Medicine> getMedicines() {

        return new ArrayList<>(medicines);
    }

    // Add medicine
    public void addMedicine(Medicine medicine) {

        medicines.add(medicine);

        saveMedicines();
    }

    // Search medicine
    public Medicine searchMedicine(String name) {

        for (Medicine m : medicines) {

            if (m.getName().equalsIgnoreCase(name)) {
                return m;
            }
        }

        return null;
    }

    // Search medicine by ID
public Medicine searchMedicineById(int id) {

    for (Medicine m : medicines) {

        if (m.getId() == id) {
            return m;
        }
    }

    return null;
}

    // Sort medicines by expiry date
    public ArrayList<Medicine> getSortedMedicines() {

        ArrayList<Medicine> sorted =
            new ArrayList<>(medicines);

        sorted.sort(
            Comparator.comparing(Medicine::getExpiryDate)
        );

        return sorted;
    }

    // Sell medicine
    public void sellMedicine(int id, int count) {

        for (Medicine m : medicines) {

            if (m.getId() == id) {

                m.sell(count);

                saveMedicines();

                return;
            }
        }

        throw new IllegalArgumentException(
            "Medicine not found!"
        );
    }

    // Calculate total remaining tablets
    public int getTotalStock() {

        int total = 0;

        for (Medicine m : medicines) {

            total = total + m.getQuantity();
        }

        return total;
    }

    // Save medicine data
    public void saveMedicines() {

        try (
            ObjectOutputStream out =
                new ObjectOutputStream(
                    new FileOutputStream(FILE_NAME))
        ) {

            out.writeObject(medicines);

        }
        catch (IOException e) {

            e.printStackTrace();
        }
    }

    // Load saved medicine data
    @SuppressWarnings("unchecked")
    private ArrayList<Medicine> loadMedicines() {

        File file = new File(FILE_NAME);

        if (!file.exists()) {

            return new ArrayList<>();
        }

        try (
            ObjectInputStream in =
                new ObjectInputStream(
                    new FileInputStream(FILE_NAME))
        ) {

            return (ArrayList<Medicine>) in.readObject();

        }
        catch (IOException | ClassNotFoundException e) {

            e.printStackTrace();

            return new ArrayList<>();
        }
    }

    // Add sample medicines
    private void addSampleData() {

        medicines.add(new Medicine(
            1, "Paracetamol", "Fever", 50,
            LocalDate.now().plusDays(10)
        ));

        medicines.add(new Medicine(
            2, "Cetirizine", "Allergy", 30,
            LocalDate.now().plusDays(25)
        ));

        medicines.add(new Medicine(
            3, "Dolo 650", "Fever", 40,
            LocalDate.now().plusDays(45)
        ));

        medicines.add(new Medicine(
            4, "Vitamin C", "Immunity", 25,
            LocalDate.now().plusDays(60)
        ));

        medicines.add(new Medicine(
            5, "Amoxicillin", "Infection", 20,
            LocalDate.now().minusDays(2)
        ));

        saveMedicines();
    }
    public void deleteMedicine(int id) {
    medicines.removeIf(medicine -> medicine.getId() == id);
    saveMedicines();
}
public void updateMedicine(Medicine medicine) {

    for (int i = 0; i < medicines.size(); i++) {

        if (medicines.get(i).getId() == medicine.getId()) {

            medicines.set(i, medicine);

            saveMedicines();

            return;
        }
    }
}
}