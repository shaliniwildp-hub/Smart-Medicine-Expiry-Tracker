import java.io.Serializable;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;

public class Medicine implements Serializable {

    private int id;
    private String name;
    private String uses;
    private int quantity;
    private LocalDate expiryDate;

    // Constructor
    public Medicine(int id, String name, String uses,
                    int quantity, LocalDate expiryDate) {

        this.id = id;
        this.name = name;
        this.uses = uses;
        this.quantity = quantity;
        this.expiryDate = expiryDate;
    }

    // Getters
    public int getId() {
        return id;
    }

    public String getName() {
        return name;
    }

    public String getUses() {
        return uses;
    }

    public int getQuantity() {
        return quantity;
    }

    public LocalDate getExpiryDate() {
        return expiryDate;
    }

    //setter
    public void setName(String name) {
    this.name = name;
}

public void setUses(String uses) {
    this.uses = uses;
}

public void setQuantity(int quantity) {
    this.quantity = quantity;
}

public void setExpiryDate(LocalDate expiryDate) {
    this.expiryDate = expiryDate;
}

    // Calculate remaining expiry days
    public long getRemainingDays() {

        return ChronoUnit.DAYS.between(
            LocalDate.now(), expiryDate
        );
    }

    // Sell tablets
    public void sell(int count) {

        if (count <= 0 || count > quantity) {
            throw new IllegalArgumentException(
                "Invalid quantity!"
            );
        }

        if (getRemainingDays() < 0) {
            throw new IllegalArgumentException(
                "Cannot sell expired medicine!"
            );
        }

        quantity = quantity - count;
    }

    // Display medicine details
    @Override
    public String toString() {

        return name + " - " + uses;
    }
}