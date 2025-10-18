# Agricultural Analysis Microservices Platform

## Project Overview
The Agricultural Analysis Microservices Platform is designed to process satellite data, weather data, and soil data to provide machine learning-powered insights into crop health for farmers. The platform utilizes various specialized machine learning models to analyze NDVI, spectral data, weather patterns, and soil properties.

## Key Features
- Real-time ingestion and processing of satellite data from Sentinel-2.
- Multi-model machine learning analysis pipeline with high accuracy.
- Land-based analysis filtering to ensure data is specific to registered farmer land parcels.
- Event-driven architecture using RabbitMQ for message queuing.
- JWT-authenticated farmer portal for land management.
- Integration with a conversational UI for AI-generated recommendations.

## Tech Stack
- **Backend Services:** Python FastAPI for ML analysis and data ingestion, Node.js/Express for user-facing API.
- **Databases:** TimescaleDB for temporal data storage, PostgreSQL for analyzed results and user management.
- **Machine Learning:** scikit-learn, TensorFlow, and PyTorch for various ML models.
- **Infrastructure:** Docker and Docker Compose for container orchestration, GitHub Actions for CI/CD, Nginx for reverse proxy in production.

## Project Structure
The project is organized into multiple services, each responsible for specific functionalities, including data ingestion, machine learning analysis, and user management.

## Getting Started
To set up the project locally, follow the instructions in the `README.md` file located in the root directory. Ensure you have the required dependencies and environment variables configured.

## Contributing
Contributions are welcome! Please follow the coding guidelines and ensure that all new code is covered by tests. Refer to the `.github/instructions/project.instructions.md` for detailed project instructions.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.