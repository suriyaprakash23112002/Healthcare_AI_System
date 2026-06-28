CREATE DATABASE healthcare_ai;

USE healthcare_ai;

CREATE TABLE users(
id INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(100),
email VARCHAR(100) UNIQUE,
password VARCHAR(255),
role VARCHAR(20)
);

CREATE TABLE patients(
patient_id INT AUTO_INCREMENT PRIMARY KEY,
user_id INT,
age INT,
gender VARCHAR(20),
phone VARCHAR(20),
address TEXT,
blood_group VARCHAR(10),
FOREIGN KEY(user_id)
REFERENCES users(id)
);

CREATE TABLE doctors(
doctor_id INT AUTO_INCREMENT PRIMARY KEY,
user_id INT,
specialization VARCHAR(100),
experience INT,
FOREIGN KEY(user_id)
REFERENCES users(id)
);

CREATE TABLE appointments(
appointment_id INT AUTO_INCREMENT PRIMARY KEY,
patient_id INT,
doctor_id INT,
appointment_date DATE,
appointment_time TIME,
status VARCHAR(30) DEFAULT 'Pending',
FOREIGN KEY(patient_id)
REFERENCES patients(patient_id),
FOREIGN KEY(doctor_id)
REFERENCES doctors(doctor_id)
);

CREATE TABLE predictions(
prediction_id INT AUTO_INCREMENT PRIMARY KEY,
patient_id INT,
symptoms TEXT,
disease VARCHAR(100),
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY(patient_id)
REFERENCES patients(patient_id)
);

