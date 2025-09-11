import requests
import sys
import os
import json
from datetime import datetime
import time

class AIDocumentSystemTester:
    def __init__(self, base_url="https://researchgpt-2.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.uploaded_document_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if endpoint else f"{self.api_url}/"
        headers = {'Content-Type': 'application/json'} if not files else {}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files)
                else:
                    response = requests.post(url, json=data, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(str(response_data)) < 500:
                        print(f"   Response: {response_data}")
                    elif isinstance(response_data, list):
                        print(f"   Response: List with {len(response_data)} items")
                    else:
                        print(f"   Response: Large data object")
                except:
                    print(f"   Response: Non-JSON response")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text[:200]}")

            return success, response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )
        return success

    def test_upload_document(self):
        """Test document upload with a sample PDF"""
        print("\n📄 Creating sample PDF for testing...")
        
        # Create a simple PDF content for testing
        sample_pdf_content = b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj

2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj

3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
/Resources <<
/Font <<
/F1 5 0 R
>>
>>
>>
endobj

4 0 obj
<<
/Length 44
>>
stream
BT
/F1 12 Tf
72 720 Td
(Sample Scientific Document) Tj
ET
endstream
endobj

5 0 obj
<<
/Type /Font
/Subtype /Type1
/BaseFont /Helvetica
>>
endobj

xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000274 00000 n 
0000000369 00000 n 
trailer
<<
/Size 6
/Root 1 0 R
>>
startxref
466
%%EOF"""

        files = {
            'file': ('test_document.pdf', sample_pdf_content, 'application/pdf')
        }
        
        success, response = self.run_test(
            "Document Upload",
            "POST",
            "documents/upload",
            200,
            files=files
        )
        
        if success and isinstance(response, dict) and 'id' in response:
            self.uploaded_document_id = response['id']
            print(f"   📋 Document ID: {self.uploaded_document_id}")
        
        return success

    def test_get_documents(self):
        """Test getting all documents"""
        success, response = self.run_test(
            "Get All Documents",
            "GET",
            "documents",
            200
        )
        return success

    def test_get_specific_document(self):
        """Test getting a specific document"""
        if not self.uploaded_document_id:
            print("❌ Skipping - No uploaded document ID available")
            return False
            
        success, response = self.run_test(
            "Get Specific Document",
            "GET",
            f"documents/{self.uploaded_document_id}",
            200
        )
        return success

    def test_query_document(self):
        """Test querying a document"""
        if not self.uploaded_document_id:
            print("❌ Skipping - No uploaded document ID available")
            return False
            
        query_data = {
            "document_id": self.uploaded_document_id,
            "question": "What is this document about?"
        }
        
        success, response = self.run_test(
            "Query Document",
            "POST",
            f"documents/{self.uploaded_document_id}/query",
            200,
            data=query_data
        )
        
        if success:
            print("   🤖 AI Query completed successfully")
            if isinstance(response, dict):
                print(f"   📊 Confidence Score: {response.get('confidence_score', 'N/A')}")
                print(f"   🚩 Flagged: {response.get('flagged', 'N/A')}")
                print(f"   ⚠️  Hallucination Risk: {response.get('hallucination_risk', 'N/A')}")
        
        return success

    def test_get_document_queries(self):
        """Test getting queries for a specific document"""
        if not self.uploaded_document_id:
            print("❌ Skipping - No uploaded document ID available")
            return False
            
        success, response = self.run_test(
            "Get Document Queries",
            "GET",
            f"documents/{self.uploaded_document_id}/queries",
            200
        )
        return success

    def test_get_all_queries(self):
        """Test getting all queries"""
        success, response = self.run_test(
            "Get All Queries",
            "GET",
            "queries",
            200
        )
        return success

    def test_get_audit_logs(self):
        """Test getting audit logs"""
        success, response = self.run_test(
            "Get Audit Logs",
            "GET",
            "audit/logs",
            200
        )
        return success

    def test_get_metrics(self):
        """Test getting responsible AI metrics"""
        success, response = self.run_test(
            "Get Responsible AI Metrics",
            "GET",
            "audit/metrics",
            200
        )
        
        if success and isinstance(response, dict):
            print("   📈 Metrics Summary:")
            print(f"      Total Queries: {response.get('total_queries', 'N/A')}")
            print(f"      Flagged Queries: {response.get('flagged_queries', 'N/A')}")
            print(f"      Average Confidence: {response.get('average_confidence', 'N/A')}")
            print(f"      High Risk Responses: {response.get('high_risk_responses', 'N/A')}")
        
        return success

def main():
    print("🚀 Starting AI Document Research System Backend Tests")
    print("=" * 60)
    
    tester = AIDocumentSystemTester()
    
    # Run all tests in sequence
    test_results = []
    
    # Basic API tests
    test_results.append(tester.test_root_endpoint())
    
    # Document management tests
    test_results.append(tester.test_upload_document())
    test_results.append(tester.test_get_documents())
    test_results.append(tester.test_get_specific_document())
    
    # AI functionality tests
    test_results.append(tester.test_query_document())
    test_results.append(tester.test_get_document_queries())
    test_results.append(tester.test_get_all_queries())
    
    # Responsible AI tests
    test_results.append(tester.test_get_audit_logs())
    test_results.append(tester.test_get_metrics())
    
    # Print final results
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)
    print(f"✅ Tests Passed: {tester.tests_passed}")
    print(f"❌ Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"📈 Success Rate: {(tester.tests_passed/tester.tests_run*100):.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("\n🎉 All backend tests passed! The API is working correctly.")
        return 0
    else:
        print(f"\n⚠️  {tester.tests_run - tester.tests_passed} test(s) failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())