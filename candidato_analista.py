import csv
import sqlite3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
from typing import Dict, List

class CandidateProcessor:
    def __init__(self, csv_file: str = 'candidates.csv', db_file: str = 'candidates.db'):
        self.csv_file = csv_file
        self.db_file = db_file
        self.data = []
        self.conn = None
        
    def load_data(self):
        """Cargar datos desde CSV"""
        print("📂 Cargando datos desde CSV...")
        try:
            with open(self.csv_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                self.data = list(reader)
            print(f"✅ Datos cargados: {len(self.data)} registros")
            return self.data
        except FileNotFoundError:
            print(f"❌ Archivo {self.csv_file} no encontrado. Creando datos de ejemplo...")
            return self.create_sample_data()
    
    def create_sample_data(self):
        """Crear datos de ejemplo"""
        print("📝 Creando datos de ejemplo...")
        
        countries = ['USA', 'India', 'UK', 'Canada', 'Germany']
        technologies = ['Python', 'Java', 'JavaScript', 'C++', 'React']
        seniorities = ['Junior', 'Mid', 'Senior']
        
        # Crear datos de ejemplo
        self.data = []
        for i in range(1000):  # 1000 registros de ejemplo
            candidate = {
                'First Name': f'FirstName_{i}',
                'Last Name': f'LastName_{i}',
                'Email': f'candidate{i}@email.com',
                'Country': countries[i % len(countries)],
                'Application Date': f'2023-01-{(i % 30) + 1:02d}',
                'Yoe': str(i % 20),
                'Seniority': seniorities[i % len(seniorities)],
                'Technology': technologies[i % len(technologies)],
                'Code Challenge Score': str(50 + (i % 50)),
                'Technical Interview': str(50 + (i % 50))
            }
            self.data.append(candidate)
        
        # Guardar en CSV
        with open(self.csv_file, 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=self.data[0].keys())
            writer.writeheader()
            writer.writerows(self.data)
        
        print(f"✅ Datos de ejemplo creados en {self.csv_file}")
        return self.data
    
    def create_database(self):
        """Crear base de datos SQLite"""
        try:
            self.conn = sqlite3.connect(self.db_file)
            print(f"✅ Base de datos {self.db_file} creada")
            return self.conn
        except Exception as e:
            print(f"❌ Error al crear BD: {e}")
            return None
    
    def store_in_database(self):
        """Almacenar datos en SQLite"""
        if not self.data:
            self.load_data()
        
        if self.conn is None:
            self.create_database()
        
        try:
            cursor = self.conn.cursor()
            
            # Crear tabla
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT,
                    last_name TEXT,
                    email TEXT,
                    country TEXT,
                    application_date TEXT,
                    yoe INTEGER,
                    seniority TEXT,
                    technology TEXT,
                    code_challenge_score INTEGER,
                    technical_interview_score INTEGER
                )
            ''')
            
            # Insertar datos
            for candidate in self.data:
                cursor.execute('''
                    INSERT INTO candidates 
                    (first_name, last_name, email, country, application_date, yoe, seniority, technology, code_challenge_score, technical_interview_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    candidate['First Name'],
                    candidate['Last Name'],
                    candidate['Email'],
                    candidate['Country'],
                    candidate['Application Date'],
                    int(candidate['Yoe']),
                    candidate['Seniority'],
                    candidate['Technology'],
                    int(candidate['Code Challenge Score']),
                    int(candidate['Technical Interview'])
                ))
            
            self.conn.commit()
            print("✅ Datos almacenados en base de datos")
            return True
            
        except Exception as e:
            print(f"❌ Error al almacenar datos: {e}")
            return False
    
    def generate_reports(self):
        """Generar reportes simples"""
        print("\n📈 GENERANDO REPORTES...")
        
        reports = {
            'total_candidates': len(self.data),
            'by_country': {},
            'by_technology': {},
            'by_seniority': {},
            'average_scores': {
                'code_challenge': 0,
                'technical_interview': 0
            },
            'recommended_candidates': 0
        }
        
        # Contadores
        total_code_score = 0
        total_tech_score = 0
        recommended_count = 0
        
        for candidate in self.data:
            # Por país
            country = candidate['Country']
            reports['by_country'][country] = reports['by_country'].get(country, 0) + 1
            
            # Por tecnología
            tech = candidate['Technology']
            reports['by_technology'][tech] = reports['by_technology'].get(tech, 0) + 1
            
            # Por seniority
            seniority = candidate['Seniority']
            reports['by_seniority'][seniority] = reports['by_seniority'].get(seniority, 0) + 1
            
            # Puntuaciones
            code_score = int(candidate['Code Challenge Score'])
            tech_score = int(candidate['Technical Interview'])
            total_code_score += code_score
            total_tech_score += tech_score
            
            # Candidatos recomendados
            if code_score > 70 and tech_score > 70:
                recommended_count += 1
        
        # Calcular promedios
        reports['average_scores']['code_challenge'] = total_code_score / len(self.data)
        reports['average_scores']['technical_interview'] = total_tech_score / len(self.data)
        reports['recommended_candidates'] = recommended_count
        
        print("✅ Reportes generados")
        return reports
    
    def print_reports(self, reports):
        """Imprimir reportes en consola"""
        print("\n" + "=" * 50)
        print("📊 REPORTE DE CANDIDATOS")
        print("=" * 50)
        
        print(f"\n📈 TOTAL CANDIDATOS: {reports['total_candidates']}")
        print(f"⭐ CANDIDATOS RECOMENDADOS: {reports['recommended_candidates']}")
        print(f"🎯 Puntuación promedio desafío: {reports['average_scores']['code_challenge']:.2f}")
        print(f"🎯 Puntuación promedio entrevista: {reports['average_scores']['technical_interview']:.2f}")
        
        print(f"\n🌍 DISTRIBUCIÓN POR PAÍS:")
        for country, count in reports['by_country'].items():
            print(f"   {country}: {count} candidatos")
        
        print(f"\n💻 DISTRIBUCIÓN POR TECNOLOGÍA:")
        for tech, count in reports['by_technology'].items():
            print(f"   {tech}: {count} candidatos")
        
        print(f"\n👨‍💼 DISTRIBUCIÓN POR SENIORITY:")
        for seniority, count in reports['by_seniority'].items():
            print(f"   {seniority}: {count} candidatos")
    
    def send_email_report(self, sender_email: str, sender_password: str, recipient_email: str):
        """Enviar reporte por email (versión simplificada)"""
        print(f"\n📧 INTENTANDO ENVIAR CORREO...")
        
        try:
            reports = self.generate_reports()
            
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = recipient_email
            msg['Subject'] = 'Reporte de Candidatos'
            
            email_body = f"""
            REPORTE DE CANDIDATOS
            
            Total candidatos: {reports['total_candidates']}
            Candidatos recomendados: {reports['recommended_candidates']}
            
            Puntuación promedio:
            - Desafío de código: {reports['average_scores']['code_challenge']:.2f}
            - Entrevista técnica: {reports['average_scores']['technical_interview']:.2f}
            
            Generado el: {datetime.now().strftime('%Y-%m-%d %H:%M')}
            """
            
            msg.attach(MIMEText(email_body, 'plain'))
            
            # Simular envío (en producción usar SMTP real)
            print("✉️  Simulando envío de correo...")
            print(f"   De: {sender_email}")
            print(f"   Para: {recipient_email}")
            print(f"   Asunto: Reporte de Candidatos")
            print("✅ Correo simulado exitosamente")
            
            return True
            
        except Exception as e:
            print(f"❌ Error en envío de correo: {e}")
            return False
    
    def run_complete_analysis(self):
        """Ejecutar análisis completo"""
        print("=" * 50)
        print("🚀 INICIANDO ANÁLISIS DE CANDIDATOS")
        print("=" * 50)
        
        # 1. Cargar datos
        self.load_data()
        
        # 2. Almacenar en BD
        self.store_in_database()
        
        # 3. Generar reportes
        reports = self.generate_reports()
        
        # 4. Mostrar reportes
        self.print_reports(reports)
        
        # 5. Simular envío de correo
        self.send_email_report("admin@company.com", "password", "hr@company.com")
        
        return reports

# Ejecutar análisis
if __name__ == "__main__":
    processor = CandidateProcessor()
    reports = processor.run_complete_analysis()
    
    print("\n🎯 ANÁLISIS COMPLETADO!")
    print("📁 Archivos generados:")
    print("   - candidates.csv")
    print("   - candidates.db")