import os
import json
import uuid
import datetime
import random
from pathlib import Path

# Google Cloud imports
from google.cloud import speech
from google.cloud import texttospeech
import google.generativeai as genai

class ParatusHealthAI:
    def __init__(self):
        # Set up Google Cloud credentials
        # Assumes GOOGLE_APPLICATION_CREDENTIALS environment variable is set
        # or credentials are configured through gcloud CLI
        
        # Initialize Google Speech-to-Text
        self.speech_client = speech.SpeechClient()
        
        # Initialize Google Text-to-Speech
        self.tts_client = texttospeech.TextToSpeechClient()
        
        # Initialize Google Gemini
        # API key should be set in environment: os.environ["GOOGLE_API_KEY"] = "your_api_key"
        genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
        
        # Get Gemini model
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Load Schmitt-Thompson protocols
        self.protocols = self.load_protocols()
        
        # Patient data storage
        self.patients_dir = Path("patients")
        self.patients_dir.mkdir(exist_ok=True)
        
        # Assessment data
        self.current_assessment = {}
        
        # Schmitt-Thompson system prompt for Gemini
        self.st_system_prompt = """
        You are a medical AI assistant trained to analyze patient responses following the Schmitt-Thompson protocols.
        These are evidence-based clinical guidelines for telephone triage and assessment.
        
        Based on patient responses, you should:
        1. Identify the primary complaint
        2. Determine appropriate triage level (Low, Medium-Stable, Medium-Worsening, High, Critical)
        3. Suggest potential diagnoses with confidence levels
        4. Recommend appropriate next steps
        
        Format your response as a JSON object with the following structure:
        {
          "analysis": {
            "location": string,
            "severity": string,
            "urgency_level": string,
            "diagnoses": [
              {
                "condition": string,
                "confidence": number
              }
            ],
            "recommendation": {
              "action": string,
              "urgency": string
            }
          }
        }
        
        Do not include any text outside the JSON structure.
        """

    def load_protocols(self):
        """Load Schmitt-Thompson protocol definitions"""
        # In a real implementation, these would be loaded from files
        # This is a simplified version for the POC
        return {
            "abdominal_pain": {
                "questions": [
                    "Can you describe where in your abdomen you feel the pain?",
                    "On a scale of 1 to 10, how severe is the pain?",
                    "How long have you been experiencing this pain?",
                    "Have you noticed the pain getting worse over time?",
                    "Have you experienced any fever, nausea, or vomiting?",
                    "Have you had any changes in bowel movements?"
                ]
            },
            "chest_pain": {
                "questions": [
                    "Can you describe where in your chest you feel the pain?",
                    "On a scale of 1 to 10, how severe is the pain?",
                    "How long have you been experiencing this pain?",
                    "Does the pain radiate to your arm, jaw, or back?",
                    "Are you experiencing shortness of breath?",
                    "Do you have a history of heart problems?"
                ]
            },
            "headache": {
                "questions": [
                    "Can you describe the nature of your headache?",
                    "On a scale of 1 to 10, how severe is the pain?",
                    "How long have you been experiencing this headache?",
                    "Have you had any nausea, vomiting, or sensitivity to light?",
                    "Have you experienced any changes in vision or speech?",
                    "Have you had any recent injuries to your head?"
                ]
            },
            "general_assessment": {
                "questions": [
                    "Could you describe your symptoms in detail?",
                    "When did these symptoms first appear?",
                    "Have the symptoms been getting better, worse, or staying the same?",
                    "Have you tried any treatments or medications?",
                    "Do you have any known medical conditions?",
                    "Are you experiencing any pain? If so, on a scale of 1 to 10, how severe is it?"
                ]
            }
        }

    def text_to_speech(self, text):
        """Convert text to speech using Google Text-to-Speech"""
        print(f"AI: {text}")
        
        # Set the text input to be synthesized
        synthesis_input = texttospeech.SynthesisInput(text=text)
        
        # Build the voice request
        voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name="en-US-Neural2-F",  # Using a female neural voice
            ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
        )
        
        # Select the type of audio file
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=1.0,  # Normal speaking rate
            pitch=0.0  # Default pitch
        )
        
        # Perform the text-to-speech request
        response = self.tts_client.synthesize_speech(
            input=synthesis_input, voice=voice, audio_config=audio_config
        )
        
        # Write the response to the output file
        output_file = "output.mp3"
        with open(output_file, "wb") as out:
            out.write(response.audio_content)
        
        # Play the audio file (platform dependent)
        # For simplicity, we'll just indicate this in the console
        print(f"[Audio played: {output_file}]")
        
        # In a real implementation, you would use a library like pygame or playsound to play the audio

    def speech_to_text(self):
        """Convert speech to text using Google Speech-to-Text"""
        print("Listening...")
        
        # In a real implementation, you would record audio from the microphone
        # For this POC, we'll simulate this with a mock recording function
        audio_content = self.record_audio()
        
        # Configure the speech recognition request
        audio = speech.RecognitionAudio(content=audio_content)
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=16000,
            language_code="en-US",
            enable_automatic_punctuation=True,
            model="medical_conversation"  # Using a medical-specific model if available
        )
        
        # Perform the speech recognition
        response = self.speech_client.recognize(config=config, audio=audio)
        
        # Process the response
        transcript = ""
        for result in response.results:
            transcript += result.alternatives[0].transcript
        
        print(f"Patient: {transcript}")
        return transcript
    
    def record_audio(self):
        """Mock function to simulate recording audio"""
        # In a real implementation, this would use a library like pyaudio to record from a microphone
        print("[Simulating audio recording... press Enter when done speaking]")
        input()  # Wait for user to press Enter
        
        # For testing purposes, we're returning an empty audio content
        # In a real implementation, this would be the actual audio bytes
        return b""
    
    def get_text_input(self, prompt):
        """Get text input from the user (for testing without audio)"""
        self.text_to_speech(prompt)
        print("Enter your response (text input for testing): ")
        return input()

    def generate_patient_id(self):
        """Generate a unique patient ID"""
        year = datetime.datetime.now().year
        sequence = random.randint(1, 9999)  # In production, this would be sequential
        return f"PAT-{year}-{sequence:04d}"

    def onboard_patient(self, use_voice=False):
        """Onboard a new patient"""
        self.text_to_speech("Welcome to Paratus Health. I'll be assisting with your intake today.")
        self.text_to_speech("Before we begin, could you please state your full name?")
        
        # Get patient name
        if use_voice:
            patient_name = self.speech_to_text()
        else:
            patient_name = self.get_text_input("Please state your full name:")
        
        # Initialize patient record
        patient_id = self.generate_patient_id()
        patient = {
            "patient_id": patient_id,
            "name": patient_name,
            "onboarding_date": datetime.datetime.now().isoformat(),
            "assessments": []
        }
        
        # Get basic patient info
        self.text_to_speech(f"Thank you, {patient_name.split()[0]}. Could you please state your date of birth?")
        if use_voice:
            dob = self.speech_to_text()
        else:
            dob = self.get_text_input("Please state your date of birth:")
        patient["date_of_birth"] = dob
        
        self.text_to_speech("Do you have any known allergies?")
        if use_voice:
            allergies = self.speech_to_text()
        else:
            allergies = self.get_text_input("List any allergies:")
        patient["allergies"] = allergies
        
        self.text_to_speech("Are you currently taking any medications?")
        if use_voice:
            medications = self.speech_to_text()
        else:
            medications = self.get_text_input("List any medications:")
        patient["medications"] = medications
        
        # Save patient data
        self.save_patient_data(patient)
        
        # Initialize current assessment
        self.current_assessment = {
            "patient_id": patient_id,
            "assessment_id": str(uuid.uuid4()),
            "visit_type": "Initial Consultation",
            "timestamp": datetime.datetime.now().isoformat(),
            "responses": {},
            "analysis": {}
        }
        
        self.text_to_speech(f"Thank you, {patient_name.split()[0]}. Your patient ID is {patient_id}.")
        self.text_to_speech("Now I'll ask you some questions about your symptoms.")
        
        return patient

    def save_patient_data(self, patient):
        """Save patient data to file"""
        file_path = self.patients_dir / f"{patient['patient_id']}.json"
        with open(file_path, 'w') as f:
            json.dump(patient, f, indent=2)

    def update_patient_data(self, patient_id, assessment):
        """Update patient record with new assessment"""
        file_path = self.patients_dir / f"{patient_id}.json"
        if file_path.exists():
            with open(file_path, 'r') as f:
                patient = json.load(f)
            
            patient["assessments"].append(assessment)
            
            with open(file_path, 'w') as f:
                json.dump(patient, f, indent=2)

    def determine_chief_complaint(self, use_voice=False):
        """Determine the patient's primary symptom"""
        self.text_to_speech("What is your main concern today?")
        
        if use_voice:
            chief_complaint = self.speech_to_text()
        else:
            chief_complaint = self.get_text_input("What is your main concern today?")
        
        chief_complaint = chief_complaint.lower()
        
        # Store the response
        self.current_assessment["responses"]["chief_complaint"] = chief_complaint
        
        # Determine which protocol to use
        selected_protocol = "general_assessment"  # Default
        
        if any(term in chief_complaint for term in ["abdomen", "stomach", "belly", "gut"]):
            selected_protocol = "abdominal_pain"
        elif any(term in chief_complaint for term in ["chest", "heart", "breathing"]):
            selected_protocol = "chest_pain"
        elif any(term in chief_complaint for term in ["head", "headache", "migraine"]):
            selected_protocol = "headache"
        
        self.current_assessment["protocol"] = selected_protocol
        return selected_protocol

    def conduct_assessment(self, protocol_name, use_voice=False):
        """Conduct a symptom assessment using the specified protocol"""
        # Get the protocol
        protocol = self.protocols.get(protocol_name)
        if not protocol:
            self.text_to_speech("I'm sorry, I don't have a specific protocol for your symptoms. I'll use a general assessment.")
            protocol = self.protocols.get("general_assessment")
        
        # Ask protocol-specific questions
        for question in protocol["questions"]:
            self.text_to_speech(question)
            
            if use_voice:
                response = self.speech_to_text()
            else:
                response = self.get_text_input(question)
            
            # Store response
            question_key = question.lower().replace("?", "").replace(" ", "_")[:30]
            self.current_assessment["responses"][question_key] = response
        
        # Analyze responses using Google Gemini
        self.analyze_responses_with_gemini(protocol_name)
        
        return True

    def analyze_responses_with_gemini(self, protocol_name):
        """Analyze patient responses using Gemini and Schmitt-Thompson protocols"""
        responses = self.current_assessment["responses"]
        
        # Create a comprehensive prompt for Gemini with all patient responses
        prompt = f"""
        Protocol: {protocol_name}
        
        Patient Responses:
        Primary Complaint: {responses.get('chief_complaint', 'Not provided')}
        
        """
        
        # Add all patient responses to the prompt
        for key, value in responses.items():
            if key != 'chief_complaint':
                # Convert response key back to a readable question
                question = key.replace('_', ' ').capitalize()
                prompt += f"{question}: {value}\n"
        
        # Add instructions for Gemini to analyze using Schmitt-Thompson protocols
        prompt += """
        Please analyze these patient responses according to Schmitt-Thompson protocols.
        Determine the appropriate triage level, potential diagnoses with confidence levels,
        and recommended next steps. Structure your response as a JSON object.
        """
        
        # Call Gemini model with system prompt and user prompt
        response = self.model.generate_content(
            [
                {"role": "system", "content": self.st_system_prompt},
                {"role": "user", "content": prompt}
            ]
        )
        
        # Extract and parse the JSON response
        try:
            # Clean the response text to ensure it's valid JSON
            response_text = response.text
            # Remove any markdown code block indicators if present
            response_text = response_text.replace("```json", "").replace("```", "").strip()
            
            analysis = json.loads(response_text)
            
            # Update the current assessment with the analysis
            self.current_assessment["analysis"] = analysis.get("analysis", {})
            
        except Exception as e:
            print(f"Error parsing Gemini response: {e}")
            print(f"Response was: {response.text}")
            
            # Fallback to a default analysis
            self.current_assessment["analysis"] = {
                "location": "unknown",
                "severity": "moderate",
                "urgency_level": "Medium - Stable",
                "diagnoses": [
                    {
                        "condition": "Unspecified condition",
                        "confidence": 50
                    },
                    {
                        "condition": "Requires further evaluation",
                        "confidence": 85
                    }
                ],
                "recommendation": {
                    "action": "Further clinical evaluation needed",
                    "urgency": "Medium priority"
                }
            }
        
        # Save the completed assessment
        self.update_patient_data(self.current_assessment["patient_id"], self.current_assessment)

    def generate_report(self):
        """Generate a clinical assessment report"""
        analysis = self.current_assessment.get("analysis", {})
        diagnoses = analysis.get("diagnoses", [])
        recommendation = analysis.get("recommendation", {})
        
        report = f"""
        **Patient Report**
        Clinical Assessment Summary
        Generated by Paratus Health AI • just now
        **{analysis.get('urgency_level', 'Medium - Symptoms Worsening')}**
        
        Patient ID
        **{self.current_assessment.get('patient_id', 'Unknown')}**
        
        Visit Type
        **{self.current_assessment.get('visit_type', 'Initial Consultation')}**
        
        Urgency Level
        **{analysis.get('urgency_level', 'Medium - Symptoms Worsening')}**
        
        **Key Symptoms**
        **Primary:** {self.current_assessment.get('responses', {}).get('chief_complaint', 'Unknown')}
        **Location:** {analysis.get('location', 'Unknown')}
        **Duration:** {self.current_assessment.get('responses', {}).get('how_long_have_you_been_exper', 'Unknown')}
        
        **Diagnosis**
        {diagnoses[0].get('condition', 'Unknown') if diagnoses else 'Unknown'}
        {diagnoses[0].get('confidence', 0) if diagnoses else 0}%
        {diagnoses[1].get('condition', 'Unknown') if len(diagnoses) > 1 else 'Unknown'}
        {diagnoses[1].get('confidence', 0) if len(diagnoses) > 1 else 0}%
        
        **AI Recommendation**
        **Action:** {recommendation.get('action', 'Unknown')}
        **Urgency:** {recommendation.get('urgency', 'Unknown')}
        """
        
        print("\n" + "="*50)
        print(report.strip())
        print("="*50 + "\n")
        
        return report

    def run_intake_session(self, use_voice=False):
        """Run a complete patient intake session"""
        try:
            # Onboard the patient
            patient = self.onboard_patient(use_voice)
            
            # Determine chief complaint and appropriate protocol
            protocol = self.determine_chief_complaint(use_voice)
            
            # Conduct the assessment
            success = self.conduct_assessment(protocol, use_voice)
            
            if success:
                # Generate and present report
                self.text_to_speech("Thank you for answering all the questions. I'm now generating your assessment.")
                report = self.generate_report()
                
                self.text_to_speech("I've completed your initial assessment.")
                
                # Get the top diagnosis if available
                diagnoses = self.current_assessment.get('analysis', {}).get('diagnoses', [])
                if diagnoses:
                    top_diagnosis = diagnoses[0].get('condition', 'undetermined condition')
                    self.text_to_speech(f"Based on your symptoms, the primary concern is {top_diagnosis}.")
                
                # Get the recommendation if available
                recommendation = self.current_assessment.get('analysis', {}).get('recommendation', {})
                if recommendation:
                    action = recommendation.get('action', 'follow up with a healthcare provider')
                    self.text_to_speech(f"The recommended action is: {action}.")
                
                self.text_to_speech("A healthcare provider will review this assessment shortly.")
            else:
                self.text_to_speech("I couldn't complete a full assessment. Please speak with a healthcare provider directly.")
            
            return self.current_assessment
            
        except Exception as e:
            print(f"Error in intake session: {e}")
            self.text_to_speech("I apologize, but there was an error processing your information. Please speak with a staff member.")
            return None


if __name__ == "__main__":
    # Set Google API key from environment variable
    # os.environ["GOOGLE_API_KEY"] = "your_gemini_api_key"
    
    # If using Google Cloud services, ensure credentials are set
    # os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "path/to/your/credentials.json"
    
    # Create and run the health assistant
    assistant = ParatusHealthAI()
    
    # Run with text input for testing (set to True to use voice when implemented)
    assessment = assistant.run_intake_session(use_voice=False)
    
    # In a real application, this assessment would be sent to a healthcare provider for review