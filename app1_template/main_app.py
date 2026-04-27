import streamlit as st
import zipfile
import io
import os

# --- CẤU HÌNH TRANG ---
st.set_page_config(page_title="Học Kage - Template Generator", page_icon="📝", layout="wide")

# --- HÀM TẠO FILE ZIP TRONG BỘ NHỚ ---
def create_zip_buffer(latex_code):
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
        # 1. Ghi file main.tex vào ZIP
        zip_file.writestr("main.tex", latex_code)
        
        # 2. Đọc và ghi file vietphys.sty vào ZIP
        # Xử lý đường dẫn tương đối: lùi lại 1 thư mục từ app1_template, vào packages
        sty_path = os.path.join(os.path.dirname(__file__), "..", "packages", "vietphys.sty")
        
        try:
            with open(sty_path, "r", encoding="utf-8") as f:
                sty_content = f.read()
            zip_file.writestr("vietphys.sty", sty_content)
        except FileNotFoundError:
            # Thông báo nhẹ nhàng trên UI nếu chưa tìm thấy file
            st.warning("⚠️ Chưa tìm thấy file `vietphys.sty` trong thư mục `packages/`. File ZIP tải về sẽ chỉ có `main.tex`.")

    return zip_buffer.getvalue()

# --- HÀM SINH CODE LATEX ---
def generate_latex(school, exam, grade, time, code, template, color):
    school_lines = school.split('\n')
    school_latex = r" \\ ".join(school_lines)
    hex_color = color.lstrip('#')
    
    if template == "Mẫu chuẩn Bộ GDĐT":
        return f"""\\documentclass[12pt,a4paper]{{article}}
\\usepackage{{vietphys}}
\\usepackage{{xcolor}}
\\definecolor{{maincolor}}{{HTML}}{{{hex_color}}}

\\begin{{document}}

\\noindent
\\begin{{minipage}}{{0.45\\textwidth}}
\\centering
\\textbf{{{school_latex}}} \\\\[0.1cm]
\\rule{{1.5in}}{{0.4pt}}
\\end{{minipage}}
\\hfill
\\begin{{minipage}}{{0.45\\textwidth}}
\\centering
\\textbf{{{exam}}} \\\\
\\textbf{{{grade}}} - Thời gian: {time} phút \\\\
Mã đề: \\textbf{{{code}}}
\\end{{minipage}}

\\vspace{{1cm}}
\\begin{{center}}
\\textcolor{{maincolor}}{{\\Large \\textbf{{ĐỀ THI CHÍNH THỨC}}}}
\\end{{center}}

% Bắt đầu nội dung đề thi
\\begin{{enumerate}}
    \\item Nội dung câu hỏi nằm cùng dòng với số thứ tự...
\\end{{enumerate}}

\\end{{document}}"""
    else:
        return f"""\\documentclass[11pt,a4paper]{{article}}
\\usepackage{{vietphys}}
\\usepackage{{xcolor}}
\\definecolor{{maincolor}}{{HTML}}{{{hex_color}}}

\\begin{{document}}

\\noindent\\textbf{{\\textcolor{{maincolor}}{{{school}}}}} \\hfill \\textbf{{Mã đề: {code}}} \\\\
\\noindent\\rule{{\\textwidth}}{{0.5pt}}

\\vspace{{0.5cm}}
\\begin{{center}}
\\Large \\textbf{{{exam}}} ({grade} - {time} phút)
\\end{{center}}

% Bắt đầu nội dung đề thi
\\begin{{enumerate}}
    \\item Nội dung câu hỏi nằm cùng dòng với số thứ tự...
\\end{{enumerate}}

\\end{{document}}"""

# --- GIAO DIỆN CHÍNH ---
st.title("🚀 Học Kage: Trình tạo Template LaTeX")
st.markdown("Cấu hình trực quan - Xuất code ăn liền.")
st.divider()

col_form, col_preview = st.columns([1, 1.5])

with col_form:
    st.subheader("📝 Thông tin tài liệu")
    school_name = st.text_area("Tên trường / Sở GDĐT", "Sở GD&ĐT...\nTrường THPT...", height=68)
    exam_name = st.text_input("Tên kỳ thi", "Kiểm tra Học kỳ I - Môn Vật lí")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        grade = st.selectbox("Khối lớp", ["Lớp 10", "Lớp 11", "Lớp 12"])
    with c2:
        exam_time = st.number_input("Thời gian (phút)", value=45, step=5)
    with c3:
        exam_code = st.text_input("Mã đề thi", "101")
        
    st.subheader("🎨 Giao diện Header")
    template_style = st.radio("Chọn mẫu:", ("Mẫu chuẩn Bộ GDĐT", "Mẫu trường Chuyên (Minimal)"))
    color_theme = st.color_picker("Màu sắc chủ đạo", "#0066CC")

with col_preview:
    st.subheader("💻 Real-time Output")
    
    latex_output = generate_latex(school_name, exam_name, grade, exam_time, exam_code, template_style, color_theme)
    st.code(latex_output, language='latex')
    
    # Tạo sẵn data ZIP
    zip_data = create_zip_buffer(latex_output)
    
    st.download_button(
        label="📦 Download Full Project (.zip)",
        data=zip_data,
        file_name=f"HocKage_Template_{exam_code}.zip",
        mime="application/zip",
        use_container_width=True,
        type="primary" # Nổi bật nút tải
    )
