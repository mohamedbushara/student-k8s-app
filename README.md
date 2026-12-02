# Student Management System using Docker and Kubernetes

Cloud Computing Practical Project (1) — Supervised by **Dr. Amin Mubarak Al-Amin**.

## Overview
A web-based Student Management System built with **Flask** and **SQLite**, featuring a welcoming landing page (`Index`) and a student management portal supporting:
- Add Student
- View Students
- Search Students
- Delete Student

## Architecture
`Users` -> `Kubernetes Service` -> `Flask Application Pods` -> `Database`

## Execution Steps
1. Build the application using Flask
2. Create the database
3. Create `Dockerfile`
4. Build Docker Image
5. Run the application using Docker
6. Create Kubernetes Deployment
7. Create Kubernetes Service
8. Run multiple Pods
9. Test Scaling
10. Test Self-Healing
