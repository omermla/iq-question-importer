# 🧠 IQ Question Importer

A Python-based document processing and interactive quiz application for extracting IQ questions from multiple file formats, converting them into structured database records, preserving question images, and providing an interactive web-based testing experience.

---

## 📌 Project Overview

**IQ Question Importer** is designed as an end-to-end pipeline for processing IQ test questions from different source formats.

The application separates document reading, question extraction, database persistence, API communication, and frontend presentation into dedicated components.

The complete workflow is:

```text
                 INPUT
                   │
        ┌──────────┼──────────┐
        │          │          │
       PDF        DOCX      IMAGE
                            JPG/JPEG/PNG
        │          │          │
        └──────────┼──────────┘
                   ▼
             ┌───────────┐
             │  Readers  │
             └─────┬─────┘
                   │
                   ▼
          ┌─────────────────┐
          │ Import Service  │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │ Question Model  │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │   Repository    │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │ SQLite Database │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │    Flask API    │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │    Frontend     │
          │ HTML/CSS/JS     │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │ Quiz & Results  │
          └─────────────────┘