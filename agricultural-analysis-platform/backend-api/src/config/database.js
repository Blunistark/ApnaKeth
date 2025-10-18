const { Pool } = require('pg');
require('dotenv').config();

const pool = new Pool({
  user: process.env.USER_DB_USER,
  host: process.env.USER_DB_HOST,
  database: process.env.USER_DB_NAME,
  password: process.env.USER_DB_PASSWORD,
  port: process.env.USER_DB_PORT,
});

const connectDB = async () => {
  try {
    await pool.connect();
    console.log('Database connected successfully');
  } catch (err) {
    console.error('Database connection error:', err);
    process.exit(1);
  }
};

module.exports = {
  pool,
  connectDB,
};