"""
Pinecone Vector Store for RAG
"""

import os
import json
from typing import List, Dict
from pathlib import Path
from pinecone import Pinecone, ServerlessSpec
from .embeddings import embedding_generator


class VectorStore:
    def __init__(self):
        # Initialize Pinecone
        self.pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        self.index_name = os.getenv("PINECONE_INDEX", "booking-agent-beta")
        self.namespace = ""  # Empty namespace for API compatibility

        # Get or create index
        self._setup_index()
        self.index = self.pc.Index(self.index_name)

    def _setup_index(self):
        """Create index if it doesn't exist"""
        try:
            existing_indexes = [index.name for index in self.pc.list_indexes()]

            if self.index_name not in existing_indexes:
                print(f"Creating index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=1024,  # text-embedding-3-large dimension
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1"
                    )
                )
                print(f"Index {self.index_name} created successfully")
            else:
                print(f"Index {self.index_name} already exists")
        except Exception as e:
            print(f"Error setting up index: {e}")

    def load_clinic_data(self):
        """Load and index clinic information"""
        try:
            # Load clinic info
            data_path = Path(__file__).parent.parent.parent / "data" / "clinic_info.json"
            with open(data_path, 'r') as f:
                clinic_data = json.load(f)

            # Prepare documents for indexing
            documents = []

            # Clinic details
            clinic_details = clinic_data.get("clinic_details", {})
            documents.append({
                "id": "clinic_location",
                "text": f"Clinic location and address: {clinic_details.get('location', '')}. {clinic_details.get('directions', '')}",
                "metadata": {"category": "location", "type": "clinic_info"}
            })

            documents.append({
                "id": "clinic_parking",
                "text": f"Parking information: {clinic_details.get('parking', '')}",
                "metadata": {"category": "parking", "type": "clinic_info"}
            })

            documents.append({
                "id": "clinic_hours",
                "text": f"Clinic hours of operation: {json.dumps(clinic_details.get('hours', {}))}",
                "metadata": {"category": "hours", "type": "clinic_info"}
            })

            documents.append({
                "id": "clinic_contact",
                "text": f"Contact information - Phone: {clinic_details.get('phone', '')}, Email: {clinic_details.get('email', '')}",
                "metadata": {"category": "contact", "type": "clinic_info"}
            })

            # Insurance and billing
            insurance = clinic_data.get("insurance_billing", {})
            documents.append({
                "id": "insurance_accepted",
                "text": f"Accepted insurance providers: {', '.join(insurance.get('accepted_insurance', []))}",
                "metadata": {"category": "insurance", "type": "billing"}
            })

            documents.append({
                "id": "payment_methods",
                "text": f"Payment methods accepted: {', '.join(insurance.get('payment_methods', []))}. Billing policy: {insurance.get('billing_policy', '')}",
                "metadata": {"category": "payment", "type": "billing"}
            })

            # Visit preparation
            prep = clinic_data.get("visit_preparation", {})
            documents.append({
                "id": "first_visit_docs",
                "text": f"Required documents for first visit: {', '.join(prep.get('first_visit_documents', []))}. Procedures: {prep.get('first_visit_procedures', '')}",
                "metadata": {"category": "first_visit", "type": "preparation"}
            })

            documents.append({
                "id": "what_to_bring",
                "text": f"What to bring to appointments: {', '.join(prep.get('what_to_bring', []))}",
                "metadata": {"category": "preparation", "type": "preparation"}
            })

            # Policies
            policies = clinic_data.get("policies", {})
            documents.append({
                "id": "cancellation_policy",
                "text": f"Cancellation policy: {policies.get('cancellation_policy', '')}",
                "metadata": {"category": "cancellation", "type": "policy"}
            })

            documents.append({
                "id": "late_arrival_policy",
                "text": f"Late arrival policy: {policies.get('late_arrival_policy', '')}",
                "metadata": {"category": "late_arrival", "type": "policy"}
            })

            documents.append({
                "id": "covid_protocols",
                "text": f"COVID-19 protocols: {', '.join(policies.get('covid_protocols', []))}",
                "metadata": {"category": "covid", "type": "policy"}
            })

            documents.append({
                "id": "prescription_refills",
                "text": f"Prescription refills: {policies.get('prescription_refills', '')}",
                "metadata": {"category": "prescriptions", "type": "policy"}
            })

            documents.append({
                "id": "test_results",
                "text": f"Test results: {policies.get('test_results', '')}",
                "metadata": {"category": "test_results", "type": "policy"}
            })

            # Appointment types
            apt_types = clinic_data.get("appointment_types", {})
            for apt_key, apt_info in apt_types.items():
                documents.append({
                    "id": f"appointment_type_{apt_key}",
                    "text": f"{apt_key.replace('_', ' ').title()}: Duration {apt_info.get('duration', '')}, Description: {apt_info.get('description', '')}, Cost estimate: {apt_info.get('cost_estimate', '')}",
                    "metadata": {"category": "appointment_types", "type": "service_info"}
                })

            # FAQs
            faqs = clinic_data.get("faqs", [])
            for i, faq in enumerate(faqs):
                documents.append({
                    "id": f"faq_{i}",
                    "text": f"Question: {faq.get('question', '')} Answer: {faq.get('answer', '')}",
                    "metadata": {"category": "faq", "type": "faq"}
                })

            # Generate embeddings and upsert
            print(f"Indexing {len(documents)} documents...")
            vectors = []

            for doc in documents:
                embedding = embedding_generator.generate_embedding(doc["text"])
                vectors.append({
                    "id": doc["id"],
                    "values": embedding,
                    "metadata": {
                        **doc["metadata"],
                        "text": doc["text"]
                    }
                })

            # Upsert in batches
            batch_size = 100
            for i in range(0, len(vectors), batch_size):
                batch = vectors[i:i + batch_size]
                self.index.upsert(vectors=batch, namespace=self.namespace)

            print(f"Successfully indexed {len(documents)} documents")

        except Exception as e:
            print(f"Error loading clinic data: {e}")

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Search for relevant documents"""
        try:
            # Generate query embedding
            query_embedding = embedding_generator.generate_embedding(query)

            # Search
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True,
                namespace=self.namespace
            )

            # Format results
            documents = []
            for match in results.matches:
                documents.append({
                    "id": match.id,
                    "score": match.score,
                    "text": match.metadata.get("text", ""),
                    "metadata": match.metadata
                })

            return documents

        except Exception as e:
            print(f"Error searching: {e}")
            return []


# Singleton instance
vector_store = VectorStore()
