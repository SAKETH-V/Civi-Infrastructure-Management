package civicecho;

import org.bson.Document;
import java.util.Date;

/**
 * POJO representing a single infrastructure report stored in MongoDB.
 */
public class Report {

    private String id;
    private String issueType;
    private String description;
    private String address;
    private String reporterName;
    private String status;
    private String createdAt;
    private String aiPrediction;
    private Double aiConfidence;

    public Report(Document doc) {
        this.id = doc.getObjectId("_id").toHexString();
        this.issueType = doc.getString("issue_type");
        this.description = doc.getString("description");
        this.address = doc.getString("address");
        this.reporterName = getOrDefault(doc, "reporter_name", "Anonymous");
        this.status = getOrDefault(doc, "status", "Pending");
        this.aiPrediction = doc.getString("ai_prediction");
        this.aiConfidence = doc.getDouble("ai_confidence");

        Object createdAtRaw = doc.get("created_at");
        if (createdAtRaw instanceof Date) {
            this.createdAt = new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm").format((Date) createdAtRaw);
        } else {
            this.createdAt = createdAtRaw != null ? createdAtRaw.toString() : "—";
        }
    }

    private String getOrDefault(Document doc, String key, String defaultVal) {
        String val = doc.getString(key);
        return (val != null && !val.isEmpty()) ? val : defaultVal;
    }

    public String getId() { return id; }
    public String getIssueType() { return issueType; }
    public String getDescription() { return description; }
    public String getAddress() { return address; }
    public String getReporterName() { return reporterName; }
    public String getStatus() { return status; }
    public String getCreatedAt() { return createdAt; }
    public String getAiPrediction() { return aiPrediction; }
    public Double getAiConfidence() { return aiConfidence; }

    public String getStatusSymbol() {
        switch (status) {
            case "Resolved":   return "[RESOLVED]  ";
            case "In Progress": return "[IN PROG]   ";
            default:           return "[PENDING]   ";
        }
    }

    public String toShortString() {
        String ai = (aiPrediction != null && !aiPrediction.isEmpty())
            ? " | AI: " + aiPrediction + " (" + String.format("%.1f", aiConfidence) + "%)"
            : "";
        return String.format(
            "%s ID: %s | %-22s | %-30s | %s%s",
            getStatusSymbol(),
            id,
            truncate(issueType, 22),
            truncate(address, 30),
            createdAt,
            ai
        );
    }

    public String toDetailString() {
        StringBuilder sb = new StringBuilder();
        sb.append("\n─────────────────────────────────────────────────────────\n");
        sb.append("  Report ID   : ").append(id).append("\n");
        sb.append("  Issue Type  : ").append(issueType).append("\n");
        sb.append("  Status      : ").append(status).append("\n");
        sb.append("  Address     : ").append(address).append("\n");
        sb.append("  Reporter    : ").append(reporterName).append("\n");
        sb.append("  Submitted   : ").append(createdAt).append("\n");
        sb.append("  Description : ").append(description).append("\n");
        if (aiPrediction != null && !aiPrediction.isEmpty()) {
            sb.append("  AI Predict  : ").append(aiPrediction)
              .append(" (").append(String.format("%.1f", aiConfidence)).append("% confidence)\n");
        }
        sb.append("─────────────────────────────────────────────────────────\n");
        return sb.toString();
    }

    private String truncate(String s, int max) {
        if (s == null) return "—";
        return s.length() > max ? s.substring(0, max - 1) + "…" : s;
    }
}
