import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.*;

public class MedicineWebServer {

    private static final List<MedicineData> medicines =
            new ArrayList<>();

    private static int nextId = 1;

    static class MedicineData {
        int id;
        String name;
        String category;
        int quantity;
        String expiryDate;

        MedicineData(int id, String name, String category,
                     int quantity, String expiryDate) {
            this.id = id;
            this.name = name;
            this.category = category;
            this.quantity = quantity;
            this.expiryDate = expiryDate;
        }

        String toJson() {
            return "{"
                    + "\"id\":" + id + ","
                    + "\"name\":\"" + escape(name) + "\","
                    + "\"category\":\"" + escape(category) + "\","
                    + "\"quantity\":" + quantity + ","
                    + "\"expiryDate\":\"" + escape(expiryDate) + "\""
                    + "}";
        }
    }

    public static void main(String[] args) throws IOException {

        HttpServer server = HttpServer.create(
                new InetSocketAddress(8080), 0);

        server.createContext("/api/medicines",
                MedicineWebServer::handleMedicines);

        server.setExecutor(null);
        server.start();

        System.out.println("Medicine Web Server Started!");
        System.out.println("API: http://localhost:8080/api/medicines");
    }

    private static void handleMedicines(HttpExchange exchange)
            throws IOException {

        exchange.getResponseHeaders().set(
                "Content-Type", "application/json; charset=UTF-8");

        exchange.getResponseHeaders().set(
                "Access-Control-Allow-Origin", "*");

        exchange.getResponseHeaders().set(
                "Access-Control-Allow-Methods",
                "GET, POST, PUT, DELETE, OPTIONS");

        exchange.getResponseHeaders().set(
                "Access-Control-Allow-Headers", "Content-Type");

        String method = exchange.getRequestMethod();
        String path = exchange.getRequestURI().getPath();

        if (method.equals("OPTIONS")) {
            sendResponse(exchange, 200, "");
            return;
        }

        try {
            if (path.equals("/api/medicines")) {

                if (method.equals("GET")) {
                    getMedicines(exchange);
                } else if (method.equals("POST")) {
                    addMedicine(exchange);
                } else {
                    sendResponse(exchange, 405,
                            "{\"error\":\"Method not allowed\"}");
                }

            } else if (path.startsWith("/api/medicines/")) {

                String remaining =
                        path.substring("/api/medicines/".length());

                if (remaining.endsWith("/sell")) {
                    int id = Integer.parseInt(
                            remaining.replace("/sell", ""));
                    sellMedicine(exchange, id);
                } else {
                    int id = Integer.parseInt(remaining);

                    if (method.equals("PUT")) {
                        updateMedicine(exchange, id);
                    } else if (method.equals("DELETE")) {
                        deleteMedicine(exchange, id);
                    } else {
                        sendResponse(exchange, 405,
                                "{\"error\":\"Method not allowed\"}");
                    }
                }

            } else {
                sendResponse(exchange, 404,
                        "{\"error\":\"Not found\"}");
            }

        } catch (Exception e) {
            sendResponse(exchange, 400,
                    "{\"error\":\"" + escape(e.getMessage()) + "\"}");
        }
    }

    private static void getMedicines(HttpExchange exchange)
            throws IOException {

        StringBuilder json = new StringBuilder("[");

        for (int i = 0; i < medicines.size(); i++) {
            json.append(medicines.get(i).toJson());

            if (i < medicines.size() - 1) {
                json.append(",");
            }
        }

        json.append("]");

        sendResponse(exchange, 200, json.toString());
    }

    private static void addMedicine(HttpExchange exchange)
            throws IOException {

        String body = readBody(exchange);

        String name = getString(body, "name");
        String category = getString(body, "category");
        int quantity = getNumber(body, "quantity");
        String expiryDate = getString(body, "expiryDate");

        if (name.isEmpty() || category.isEmpty()
                || expiryDate.isEmpty() || quantity < 0) {
            sendResponse(exchange, 400,
                    "{\"error\":\"Invalid medicine details\"}");
            return;
        }

        LocalDate.parse(expiryDate);

        MedicineData medicine = new MedicineData(
                nextId++, name, category, quantity, expiryDate);

        medicines.add(medicine);

        sendResponse(exchange, 201, medicine.toJson());
    }

    private static void updateMedicine(HttpExchange exchange, int id)
            throws IOException {

        MedicineData medicine = findMedicine(id);

        if (medicine == null) {
            sendResponse(exchange, 404,
                    "{\"error\":\"Medicine not found\"}");
            return;
        }

        String body = readBody(exchange);

        String name = getString(body, "name");
        String category = getString(body, "category");
        int quantity = getNumber(body, "quantity");
        String expiryDate = getString(body, "expiryDate");

        if (name.isEmpty() || category.isEmpty()
                || expiryDate.isEmpty() || quantity < 0) {
            sendResponse(exchange, 400,
                    "{\"error\":\"Invalid medicine details\"}");
            return;
        }

        LocalDate.parse(expiryDate);

        medicine.name = name;
        medicine.category = category;
        medicine.quantity = quantity;
        medicine.expiryDate = expiryDate;

        sendResponse(exchange, 200, medicine.toJson());
    }

    private static void deleteMedicine(HttpExchange exchange, int id)
            throws IOException {

        MedicineData medicine = findMedicine(id);

        if (medicine == null) {
            sendResponse(exchange, 404,
                    "{\"error\":\"Medicine not found\"}");
            return;
        }

        medicines.remove(medicine);

        sendResponse(exchange, 200,
                "{\"message\":\"Medicine deleted successfully\"}");
    }

    // Sell medicine with expiry validation
    private static void sellMedicine(HttpExchange exchange, int id)
            throws IOException {

        MedicineData medicine = findMedicine(id);

        if (medicine == null) {
            sendResponse(exchange, 404,
                    "{\"error\":\"Medicine not found\"}");
            return;
        }

        // Check expiry date before allowing sale
        LocalDate expiry = LocalDate.parse(medicine.expiryDate);

        if (expiry.isBefore(LocalDate.now())) {
            sendResponse(exchange, 400,
                    "{\"error\":\"You can't sell expired medicine.\"}");
            return;
        }

        String body = readBody(exchange);
        int sellQuantity = getNumber(body, "quantity");

        if (sellQuantity <= 0
                || sellQuantity > medicine.quantity) {
            sendResponse(exchange, 400,
                    "{\"error\":\"Invalid selling quantity\"}");
            return;
        }

        medicine.quantity -= sellQuantity;

        sendResponse(exchange, 200, medicine.toJson());
    }

    private static MedicineData findMedicine(int id) {
        for (MedicineData medicine : medicines) {
            if (medicine.id == id) {
                return medicine;
            }
        }

        return null;
    }

    private static String readBody(HttpExchange exchange)
            throws IOException {

        InputStream input = exchange.getRequestBody();
        ByteArrayOutputStream output = new ByteArrayOutputStream();

        byte[] buffer = new byte[1024];
        int length;

        while ((length = input.read(buffer)) != -1) {
            output.write(buffer, 0, length);
        }

        return output.toString("UTF-8");
    }

    private static String getString(String json, String key) {

        String pattern = "\"" + key + "\"\\s*:\\s*\"([^\"]*)\"";

        java.util.regex.Matcher matcher =
                java.util.regex.Pattern.compile(pattern).matcher(json);

        if (matcher.find()) {
            return matcher.group(1)
                    .replace("\\\"", "\"")
                    .replace("\\\\", "\\");
        }

        return "";
    }

    private static int getNumber(String json, String key) {

        String pattern = "\"" + key + "\"\\s*:\\s*(\\d+)";

        java.util.regex.Matcher matcher =
                java.util.regex.Pattern.compile(pattern).matcher(json);

        if (matcher.find()) {
            return Integer.parseInt(matcher.group(1));
        }

        return 0;
    }

    private static String escape(String value) {
        if (value == null) return "";

        return value.replace("\\", "\\\\")
                .replace("\"", "\\\"")
                .replace("\n", "\\n")
                .replace("\r", "\\r");
    }

    private static void sendResponse(
            HttpExchange exchange, int status, String response)
            throws IOException {

        byte[] bytes = response.getBytes(StandardCharsets.UTF_8);

        exchange.sendResponseHeaders(status, bytes.length);

        try (OutputStream output = exchange.getResponseBody()) {
            output.write(bytes);
        }
    }
}