package civicecho;

import com.mongodb.client.*;
import com.mongodb.client.model.Filters;
import com.mongodb.client.model.Updates;
import com.mongodb.client.result.DeleteResult;
import com.mongodb.client.result.UpdateResult;
import org.bson.Document;
import org.bson.types.ObjectId;

import java.util.ArrayList;
import java.util.Date;
import java.util.List;

/**
 * Handles all MongoDB operations for the Civic Echo admin tool.
 * Database : civic_echo
 * Collection: reports
 */
public class DBManager {

    private static final String MONGO_URI = System.getenv("MONGO_URI") != null
            ? System.getenv("MONGO_URI")
            : "mongodb://127.0.0.1:27017";

    private static final String DB_NAME = "civic_echo";
    private static final String COLLECTION = "reports";

    private MongoClient client;
    private MongoDatabase db;
    private MongoCollection<Document> reports;

    public DBManager() {
        this.client = MongoClients.create(MONGO_URI);
        this.db = client.getDatabase(DB_NAME);
        this.reports = db.getCollection(COLLECTION);
    }

    public void close() {
        if (client != null) {
            client.close();
        }
    }

    public boolean testConnection() {
        try {
            db.runCommand(new Document("ping", 1));
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    public List<Report> getAllReports() {
        List<Report> list = new ArrayList<>();
        for (Document doc : reports.find().sort(new Document("created_at", -1))) {
            list.add(new Report(doc));
        }
        return list;
    }

    public List<Report> getReportsByStatus(String status) {
        List<Report> list = new ArrayList<>();
        for (Document doc : reports.find(Filters.eq("status", status))
                .sort(new Document("created_at", -1))) {
            list.add(new Report(doc));
        }
        return list;
    }

    public List<Report> getReportsByType(String issueType) {
        List<Report> list = new ArrayList<>();
        for (Document doc : reports.find(Filters.eq("issue_type", issueType))
                .sort(new Document("created_at", -1))) {
            list.add(new Report(doc));
        }
        return list;
    }

    public Report getReportById(String id) {
        try {
            Document doc = reports.find(Filters.eq("_id", new ObjectId(id))).first();
            return doc != null ? new Report(doc) : null;
        } catch (IllegalArgumentException e) {
            return null;
        }
    }

    public boolean updateStatus(String id, String newStatus) {
        try {
            UpdateResult result = reports.updateOne(
                Filters.eq("_id", new ObjectId(id)),
                Updates.combine(
                    Updates.set("status", newStatus),
                    Updates.set("updated_at", new Date())
                )
            );
            return result.getModifiedCount() > 0;
        } catch (IllegalArgumentException e) {
            return false;
        }
    }

    public boolean deleteReport(String id) {
        try {
            DeleteResult result = reports.deleteOne(
                Filters.eq("_id", new ObjectId(id))
            );
            return result.getDeletedCount() > 0;
        } catch (IllegalArgumentException e) {
            return false;
        }
    }

    public Document getSummary() {
        long total = reports.countDocuments();
        long pending = reports.countDocuments(Filters.eq("status", "Pending"));
        long inProgress = reports.countDocuments(Filters.eq("status", "In Progress"));
        long resolved = reports.countDocuments(Filters.eq("status", "Resolved"));

        long potholes = reports.countDocuments(Filters.eq("issue_type", "Pothole"));
        long streetlights = reports.countDocuments(Filters.eq("issue_type", "Streetlight"));
        long trash = reports.countDocuments(Filters.eq("issue_type", "Trash / Illegal Dump"));

        return new Document()
            .append("total", total)
            .append("pending", pending)
            .append("in_progress", inProgress)
            .append("resolved", resolved)
            .append("potholes", potholes)
            .append("streetlights", streetlights)
            .append("trash", trash);
    }
}
