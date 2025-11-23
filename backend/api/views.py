import pandas as pd
import io
import matplotlib
matplotlib.use('Agg') # Set backend to non-interactive
import matplotlib.pyplot as plt
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth.models import User
from django.http import HttpResponse

# PDF Generation
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib import colors

# Local Imports
from .models import UploadSummary
from .serializers import UserSerializer, UploadSummarySerializer

# 1. User Registration View
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserSerializer

# 2. CSV Upload and Analysis View
class UploadCSVView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        file = request.FILES.get('file')
        
        if not file:
            return Response({"error": "No file uploaded."}, status=status.HTTP_400_BAD_REQUEST)
        
        if not file.name.endswith('.csv'):
            return Response({"error": "Please upload a .csv file."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            df = pd.read_csv(file)
            df.columns = df.columns.str.strip() # Clean headers
            
            # Analytics
            total_count = int(len(df))
            averages = df[['Flowrate', 'Pressure', 'Temperature']].mean().to_dict()
            type_distribution = df['Type'].value_counts().to_dict()
            table_data = df.to_dict(orient='records')

            summary = {
                'total_count': total_count,
                'averages': averages,
                'type_distribution': type_distribution
            }

            # Save to DB (Now including table_data)
            UploadSummary.objects.create(
                user=request.user,
                file_name=file.name,
                summary_data=summary,
                table_data=table_data 
            )

            # Keep only last 5
            user_logs = UploadSummary.objects.filter(user=request.user)
            if user_logs.count() > 5:
                user_logs.last().delete() 

            response_data = {'summary': summary, 'table_data': table_data}
            return Response(response_data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# 3. History View
class HistoryView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UploadSummarySerializer

    def get_queryset(self):
        return UploadSummary.objects.filter(user=self.request.user)[:5]

# 4. PDF Report Generation View (UPDATED)
class GeneratePDFView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        summary = request.data.get('summary')
        table_data = request.data.get('table_data')

        # Allow generation even if table_data is empty, but summary is required
        if not summary:
            return Response({"error": "Summary data is required."}, status=400)

        try:
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = 'attachment; filename="report.pdf"'
            
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []

            # Title
            title = Paragraph("Chemical Equipment Analysis Report", styles['h1'])
            title.alignment = 1
            story.append(title)
            story.append(Spacer(1, 0.2*inch))

            # --- GRAPH 1: General Distribution ---
            dist_data = summary.get('type_distribution', {})
            if dist_data:
                fig1, ax1 = plt.subplots(figsize=(6, 3))
                ax1.bar(dist_data.keys(), dist_data.values(), color=plt.cm.Set2.colors)
                ax1.set_title('Equipment Type Distribution')
                ax1.set_ylabel('Count')
                ax1.tick_params(axis='x', labelsize=7) 
                plt.tight_layout()
                
                img_buf1 = io.BytesIO()
                plt.savefig(img_buf1, format='png', dpi=100)
                img_buf1.seek(0)
                plt.close(fig1)

                story.append(Paragraph("1. General Overview", styles['h2']))
                story.append(Image(img_buf1, width=450, height=225))
                story.append(Spacer(1, 0.2*inch))

            # --- GRAPHS 2, 3, 4: Specific Parameters ---
            if table_data:
                df = pd.DataFrame(table_data)
                name_col = next((c for c in df.columns if c.lower() in ['name', 'equipment', 'equipment name', 'equipmentname']), 'Name')
                
                story.append(Paragraph("2. Parameter Breakdown", styles['h2']))

                def add_param_plot(param_name, bar_color, y_label):
                    if param_name not in df.columns: return
                    fig, ax = plt.subplots(figsize=(7, 3.5))
                    ax.bar(df[name_col], df[param_name], color=bar_color, alpha=0.8, width=0.5)
                    ax.set_title(f'{param_name} Analysis', fontsize=10)
                    ax.set_ylabel(y_label, fontsize=9)
                    ax.grid(axis='y', linestyle='--', alpha=0.5)
                    plt.xticks(rotation=45, ha='right', fontsize=7)
                    plt.yticks(fontsize=8)
                    plt.tight_layout()
                    
                    buf = io.BytesIO()
                    plt.savefig(buf, format='png', dpi=110)
                    buf.seek(0)
                    plt.close(fig)
                    
                    story.append(Paragraph(f"Analysis: {param_name}", styles['h3']))
                    story.append(Image(buf, width=480, height=240))
                    story.append(Spacer(1, 0.1*inch))

                add_param_plot('Flowrate', '#3498db', 'Flow (L/min)')
                add_param_plot('Pressure', '#e74c3c', 'Pressure (bar)')
                add_param_plot('Temperature', '#2ecc71', 'Temperature (C)')
                
            story.append(PageBreak())

            # --- 3. STATISTICAL SUMMARY (UPDATED WITH TABLE) ---
            story.append(Paragraph("3. Statistical Summary", styles['h2']))
            
            # Total Count
            story.append(Paragraph(f"<b>Total Equipment Count:</b> {summary.get('total_count', 'N/A')}", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
            
            # Averages Table by Type
            if table_data:
                try:
                    df_stats = pd.DataFrame(table_data)
                    numeric_cols = ['Flowrate', 'Pressure', 'Temperature']
                    # Ensure numeric columns
                    for col in numeric_cols:
                        if col in df_stats.columns:
                            df_stats[col] = pd.to_numeric(df_stats[col], errors='coerce')
                    
                    if 'Type' in df_stats.columns:
                        grouped = df_stats.groupby('Type')[numeric_cols].mean()
                        
                        story.append(Paragraph("<b>Averages by Equipment Type:</b>", styles['Normal']))
                        story.append(Spacer(1, 0.1*inch))

                        # Build Table Data
                        avg_headers = ['Type', 'Avg Flow (L/min)', 'Avg Press (bar)', 'Avg Temp (C)']
                        avg_rows = []
                        for type_name, row in grouped.iterrows():
                            avg_rows.append([
                                type_name,
                                f"{row.get('Flowrate', 0):.2f}",
                                f"{row.get('Pressure', 0):.2f}",
                                f"{row.get('Temperature', 0):.2f}"
                            ])
                        
                        # Add Total Average Row
                        total_means = df_stats[numeric_cols].mean()
                        avg_rows.append([
                            'Total Average',
                            f"{total_means.get('Flowrate', 0):.2f}",
                            f"{total_means.get('Pressure', 0):.2f}",
                            f"{total_means.get('Temperature', 0):.2f}"
                        ])
                        
                        avg_data_final = [avg_headers] + avg_rows
                        
                        # Create Table
                        t_avg = Table(avg_data_final)
                        t_avg.setStyle(TableStyle([
                            ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
                            ('TEXTCOLOR', (0,0), (-1,0), colors.black),
                            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                            ('BOTTOMPADDING', (0,0), (-1,0), 10),
                            ('GRID', (0,0), (-1,-1), 1, colors.black),
                            ('FONTSIZE', (0,0), (-1,-1), 9),
                            # Bold the last row (Total Average)
                            ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
                            ('BACKGROUND', (0,-1), (-1,-1), colors.whitesmoke),
                        ]))
                        story.append(t_avg)
                        story.append(Spacer(1, 0.2*inch))
                except Exception as e:
                    story.append(Paragraph(f"Error calculating type averages: {str(e)}", styles['Normal']))
            
            # Fallback for Global Averages if no table data
            if not table_data:
                avg_data = summary.get('averages', {})
                if avg_data:
                    story.append(Paragraph("<b>Global Averages:</b>", styles['Normal']))
                    story.append(Paragraph(f"&nbsp;&nbsp;&bull; Flowrate: {avg_data.get('Flowrate', 0):.2f}", styles['Normal']))
                    story.append(Paragraph(f"&nbsp;&nbsp;&bull; Pressure: {avg_data.get('Pressure', 0):.2f}", styles['Normal']))
                    story.append(Paragraph(f"&nbsp;&nbsp;&bull; Temperature: {avg_data.get('Temperature', 0):.2f}", styles['Normal']))
            
            story.append(Spacer(1, 0.3*inch))

            # --- 4. DETAILED DATA TABLE ---
            story.append(Paragraph("4. Detailed Data Table", styles['h2']))
            if table_data:
                headers = list(table_data[0].keys())
                data = [headers] + [[str(row.get(col,'')) for col in headers] for row in table_data]
                t = Table(data, repeatRows=1)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.darkslategray),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0,0), (-1,0), 10),
                    ('BOTTOMPADDING', (0,0), (-1,0), 12),
                    ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
                    ('GRID', (0,0), (-1,-1), 1, colors.black),
                    ('FONTSIZE', (0,1), (-1,-1), 9),
                ]))
                story.append(t)
            else:
                story.append(Paragraph("(No detailed data available)", styles['Normal']))

            doc.build(story)
            response.write(buffer.getvalue())
            buffer.close()
            return response

        except Exception as e:
            print(f"PDF Error: {e}")
            return Response({"error": str(e)}, status=500)