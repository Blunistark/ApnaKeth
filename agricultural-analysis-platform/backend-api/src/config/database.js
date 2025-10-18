const { Pool } = require('pg');
require('dotenv').config();

console.log('Environment variables:');
console.log('USER_DB_HOST:', process.env.USER_DB_HOST);
console.log('USER_DB_PORT:', process.env.USER_DB_PORT);
console.log('USER_DB_NAME:', process.env.USER_DB_NAME);
console.log('USER_DB_USER:', process.env.USER_DB_USER);
console.log('USER_DB_PASSWORD:', process.env.USER_DB_PASSWORD ? '***SET***' : 'NOT SET');

// User Management Database Pool
const userPool = new Pool({
  user: process.env.USER_DB_USER || 'postgres',
  host: process.env.USER_DB_HOST || 'localhost',
  database: process.env.USER_DB_NAME || 'user_management',
  password: process.env.USER_DB_PASSWORD,
  port: process.env.USER_DB_PORT || 5432,
});

// Analyzed Results Database Pool
const analyzedPool = new Pool({
  user: process.env.ANALYZED_DB_USER || 'postgres',
  host: process.env.ANALYZED_DB_HOST || 'localhost',
  database: process.env.ANALYZED_DB_NAME || 'analyzed_results',
  password: process.env.ANALYZED_DB_PASSWORD,
  port: process.env.ANALYZED_DB_PORT || 5432,
});

const connectDB = async () => {
  try {
    await userPool.query('SELECT NOW()');
    console.log('User database connected successfully');
    await analyzedPool.query('SELECT NOW()');
    console.log('Analyzed database connected successfully');
  } catch (err) {
    console.error('Database connection error:', err);
    process.exit(1);
  }
};

module.exports = {
  userPool,
  analyzedPool,
  connectDB,
};