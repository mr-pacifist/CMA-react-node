require("dotenv").config();
const { Pool } = require("pg");

const isLocalhost = process.env.DATABASE_URL.includes("localhost") || process.env.DATABASE_URL.includes("127.0.0.1");

const dbConnection = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: isLocalhost ? false : { rejectUnauthorized: false },
});

dbConnection
  .connect()
  .then(() => console.log("✅ Connected to PostgreSQL database."))
  .catch((err) => console.error("❌ Error connecting to the database:", err));

module.exports = dbConnection;
