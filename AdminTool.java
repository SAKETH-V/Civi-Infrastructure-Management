import com.mongodb.client.MongoClients;
import com.mongodb.client.MongoClient;
import com.mongodb.client.MongoDatabase;
import com.mongodb.client.MongoCollection;
import org.bson.Document;
import com.mongodb.client.model.Filters;
import static com.mongodb.client.model.Sorts.descending;

public class AdminTool {
    public static void main(String[] args) {
        // 1. Replace with your actual MongoDB Connection String
        String connectionString = "mongodb+srv://student:<password>@cluster.mongodb.net/";

        try (MongoClient mongoClient = MongoClients.create(connectionString)) {
            MongoDatabase database = mongoClient.getDatabase("CivicEchoDB");
            MongoCollection<Document> collection = database.getCollection("reports");

            System.out.println("--- CIVIC ECHO: ADMINISTRATIVE COMMAND CENTRE ---");
            System.out.println("Fetching urgent infrastructure reports...\n");

            // 2. Query for High Priority items only
            var urgentReports = collection.find(Filters.eq("priority", "High"))
                                          .sort(descending("timestamp"));

            int count = 0;
            for (Document report : urgentReports) {
                count++;
                System.out.println("Emergency Report #" + count);
                System.out.println("Category: " + report.getString("category"));
                System.out.println("Location: " + report.get("coordinates"));
                System.out.println("Status: " + report.getString("status"));
                System.out.println("-------------------------------------------");
            }

            if (count == 0) {
                System.out.println("No high-priority issues pending. Great job!");
            }
        } catch (Exception e) {
            System.err.println("Database Connection Error: " + e.getMessage());
        }
    }
}