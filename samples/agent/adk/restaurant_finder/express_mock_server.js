/**
 * Simple Express mock agent server for testing A2UI client
 */

const express = require("express");
const cors = require("cors");

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// Mock restaurants data
const RESTAURANTS = [
  {
    name: "Peking Duck House",
    detail: "Traditional Chinese cuisine with signature peking duck",
    rating: 4.7,
    address: "123 Main St, New York, NY 10001"
  },
  {
    name: "Golden Dragon",
    detail: "Modern Chinese restaurant with dim sum and seafood",
    rating: 4.5,
    address: "456 Park Ave, New York, NY 10002"
  },
  {
    name: "Jade Garden",
    detail: "Authentic Sichuan cuisine with spicy specialties",
    rating: 4.6,
    address: "789 Broadway, New York, NY 10003"
  },
  {
    name: "Red Lantern",
    detail: "Cantonese and regional Chinese dishes",
    rating: 4.4,
    address: "321 5th Ave, New York, NY 10004"
  },
  {
    name: "Ming's Palace",
    detail: "Fine dining Chinese restaurant with award-winning chefs",
    rating: 4.8,
    address: "654 Madison Ave, New York, NY 10005"
  }
];

// Agent card endpoint
app.get("/.well-known/agent-card.json", (req, res) => {
  console.log("Agent card requested");
  res.json({
    name: "Restaurant Agent",
    description: "Mock restaurant finder",
    url: "http://127.0.0.1:10002",
    version: "1.0.0"
  });
});

// Send message endpoint
app.post("/api/agent/sendMessage", (req, res) => {
  try {
    const body = req.body;
    console.log("Message received, returning restaurants");

    // Create A2UI surface with restaurant list
    const surface = {
      kind: "surface",
      layout: "list",
      parts: RESTAURANTS.map(r => ({
        kind: "surface",
        layout: "card",
        parts: [
          { kind: "text", content: r.name },
          { kind: "text", content: `Rating: ${r.rating} ⭐` },
          { kind: "text", content: r.detail },
          { kind: "text", content: `📍 ${r.address}` }
        ]
      }))
    };

    const messageId = body?.message?.messageId || "";

    res.json({
      result: {
        kind: "task",
        status: {
          state: "completed",
          message: {
            messageId,
            role: "assistant",
            kind: "message",
            parts: [
              {
                kind: "data",
                data: surface
              }
            ]
          }
        }
      }
    });

    console.log("Response sent successfully");
  } catch (err) {
    console.error("Error:", err);
    res.status(500).json({
      error: {
        message: err.message
      }
    });
  }
});

// Health check
app.get("/health", (req, res) => {
  res.json({ status: "ok" });
});

// Start server
const PORT = 10002;
const HOST = "127.0.0.1";

app.listen(PORT, HOST, () => {
  console.log(`Mock restaurant agent running on http://${HOST}:${PORT}`);
});

// Handle graceful shutdown
process.on("SIGTERM", () => {
  console.log("SIGTERM signal received: closing HTTP server");
  process.exit(0);
});

process.on("SIGINT", () => {
  console.log("SIGINT signal received: closing HTTP server");
  process.exit(0);
});
