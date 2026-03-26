import streamlit as st
import pandas as pd
import io

# this is setup for title 
st.set_page_config(page_title="Data Manager app", layout="wide")

# We need this data save data different pages 
if 'df' not in st.session_state:
    st.session_state['df'] = None
if 'file_name' not in st.session_state:
    st.session_state['file_name'] = None
if 'history' not in st.session_state:
    st.session_state['history'] = []

st.title("Data Wrangler")

# this is navigation for different pages
page = st.sidebar.selectbox("Go to:", ["Upload file", "Cleaning ", "Visualize", "Export"])

if page == "Upload file":
    st.header("Upload your file")
    
    # accaps CSV, Excel, JSON 
    uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx', 'json'])

    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith('.xlsx'):
                df = pd.read_excel(uploaded_file)
            elif uploaded_file.name.endswith('.json'):
                df = pd.read_json(uploaded_file)
            
            # save
            st.session_state['df'] = df
            st.session_state['file_name'] = uploaded_file.name
            st.success(f"Successfully loaded: {uploaded_file.name}")
            
        except Exception as e:
            st.error(f"Error loading file: {e}")

    if st.session_state['df'] is not None:
        curr_df = st.session_state['df']
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Rows", curr_df.shape[0])
        col2.metric("Columns", curr_df.shape[1])
        col3.metric("Duplicates", curr_df.duplicated().sum())

        st.subheader("Data Preview")
        st.dataframe(curr_df.head(10))

        if st.sidebar.button("Reset Session"):
            st.session_state['df'] = None
            st.rerun()
        
        
        

        if st.session_state['df'] is not None:
            df = st.session_state['df']

        st.divider()
        st.subheader("Data information and summary")

        col_info1, col_info2 = st.columns(2)

        with col_info1:
            st.write("**Column Types & Non-Null Counts**")
            info_df = pd.DataFrame({
                "Data Type": df.dtypes.astype(str),
                "Non-Null Count": df.count(),
                "Missing Values": df.isnull().sum(),
                "Missing %": (df.isnull().sum() / len(df) * 100).round(2)
            })
            st.table(info_df) 
        with col_info2:
            st.write("**Summary Statistics**")
            st.write(df.describe(include='all').fillna('-').transpose())

        # Duplicates
        if df.duplicated().any():
            st.warning(f"Found {df.duplicated().sum()} duplicate rows in this dataset.")
        else:
            st.success("No full-row duplicates detected.")


# ------------------------------ CLEANING PAGE --------------------------------
elif page == "Cleaning ":
    st.header("Data Cleaning ")
    
    if st.session_state['df'] is None:
        st.warning("Please upload a dataset first on the 'Upload file' page.")
    else:
        df = st.session_state['df']
        
        st.subheader("1. Handle Missing Values")
        null_counts = df.isnull().sum()
        
        if null_counts.sum() > 0:
            cols_with_nulls = df.columns[df.isnull().any()].tolist()
            col_to_fix = st.selectbox("Select column to clean:", cols_with_nulls)
            
            col_type = df[col_to_fix].dtype
            st.write(f"Current column type: **{col_type}**")

            action_list = ["Drop Rows", "Fill with Constant"]
            if col_type in ['float64', 'int64']:
                action_list.append("Fill with Mean/Median")
            else:
                action_list.append("Fill with Mode (Most Frequent)")
            
            action = st.selectbox("Action:", action_list)
            
            replacement_val = None
            if action == "Fill with Constant":
                replacement_val = st.text_input("Enter the value to fill:")

            if st.button("Apply Fix"):
                old_rows = len(df)
                
                if action == "Drop Rows":
                    df = df.dropna(subset=[col_to_fix])
                
                elif action == "Fill with Constant":
                    df[col_to_fix] = df[col_to_fix].fillna(replacement_val)
                
                elif "Mean" in action:
                    df[col_to_fix] = df[col_to_fix].fillna(df[col_to_fix].mean())  
                
                elif "Mode" in action:
                    df[col_to_fix] = df[col_to_fix].fillna(df[col_to_fix].mode()[0]) 
                
                # Save changes
                st.session_state['df'] = df
                st.session_state['history'].append(f"Fixed {col_to_fix} using {action}")
                st.success(f"Fixed! Rows before: {old_rows} -> Rows after: {len(df)}")
                st.rerun() 
        else:
            st.success("No missing values found!")

        st.divider()
        
        st.subheader("2. Remove Duplicates")
        dup_count = df.duplicated().sum()
        
        if dup_count > 0:
            st.write(f"Found {dup_count} duplicate rows.")
            if st.button("Clear Duplicates"):
                df = df.drop_duplicates()
                st.session_state['df'] = df
                st.session_state['history'].append("Removed duplicate rows")
                st.rerun()
        else:
            st.info("No duplicates found.")
        


        st.divider()
        st.subheader("3. Categorical Data Tools") 
        
        cat_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        if cat_cols:
            selected_cat = st.selectbox("Select text column to standardize:", cat_cols)
            
            cat_action = st.radio("Clean text:", ["Lowercase", "Uppercase", "Trim Whitespace"])
            
            if st.button("Clean Text"):
                if cat_action == "Lowercase":
                    df[selected_cat] = df[selected_cat].str.lower()
                elif cat_action == "Uppercase":
                    df[selected_cat] = df[selected_cat].str.upper()
                elif cat_action == "Trim Whitespace":
                    df[selected_cat] = df[selected_cat].str.strip()
                
                st.session_state['df'] = df
                st.session_state['history'].append(f"Standardized {selected_cat} using {cat_action}")
                st.success(f"Applied {cat_action} to {selected_cat}!")
                st.rerun()
        else:
            st.info("No text columns found to clean.")

        st.divider()
        st.subheader("4. Numeric Cleaning & Scaling")
        num_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()

        if num_cols:
            col_to_scale = st.selectbox("Select numeric column:", num_cols)
            scale_method = st.radio("Choose Action:", ["Outlier Removal (IQR)", "Min-Max Scaling", "Z-Score Standardization"])

            if st.button("Apply Numeric Transformation"):
                old_df = df.copy()
                
                if scale_method == "Outlier Removal (IQR)":
                    Q1 = df[col_to_scale].quantile(0.25)
                    Q3 = df[col_to_scale].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    df = df[(df[col_to_scale] >= lower_bound) & (df[col_to_scale] <= upper_bound)]
                    st.session_state['history'].append(f"Removed outliers from {col_to_scale}")

                elif scale_method == "Min-Max Scaling":
                    df[col_to_scale] = (df[col_to_scale] - df[col_to_scale].min()) / (df[col_to_scale].max() - df[col_to_scale].min())
                    st.session_state['history'].append(f"Applied Min-Max scaling to {col_to_scale}")

                elif scale_method == "Z-Score Standardization":
                    df[col_to_scale] = (df[col_to_scale] - df[col_to_scale].mean()) / df[col_to_scale].std()
                    st.session_state['history'].append(f"Applied Z-Score to {col_to_scale}")

                st.session_state['df'] = df
                rows_removed = len(old_df) - len(df)
                st.success(f"Success! Rows removed: {rows_removed}. Values updated.")
                st.rerun()
        else:
            st.info("No numeric columns found.")

        st.divider()
        st.subheader("Live Data Preview (Top 10 rows)")
        st.dataframe(df.head(10))
        
        
        with st.expander("Show Transformation Log"):
            for step in st.session_state['history']:
                st.write(f"- {step}")




# ------------------------------ VISUALIZATION PAGE --------------------------------
elif page == "Visualize":
    st.header(" Chart Builder")
    
    if st.session_state['df'] is None:
        st.warning("Please upload data first!")
    else:
        df = st.session_state['df']
        
        num_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
        cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        all_cols = df.columns.tolist()

        col1, col2 = st.columns(2)
        with col1:
            chart_type = st.selectbox("1. Choose Chart:", 
                ["Bar Chart", "Line Chart", "Scatter Plot", "Histogram", "Box Plot", "Heatmap"]) 
        with col2:
            x_axis = st.selectbox("2. Select X Axis:", all_cols)
            
        y_axis = None
        if chart_type not in ["Histogram", "Heatmap"]:
            y_axis = st.selectbox("3. Select Y Axis (Numbers):", num_cols)


        import matplotlib.pyplot as plt
        import seaborn as sns

        fig, ax = plt.subplots(figsize=(10, 5))

        try:
            if chart_type == "Bar Chart":
                sns.barplot(data=df.head(100), x=x_axis, y=y_axis, ax=ax) 
                st.write("💡 Tip: Good for comparing values across different groups.")
                
            elif chart_type == "Line Chart":
                sns.lineplot(data=df.head(100), x=x_axis, y=y_axis, ax=ax)
                st.write("💡 Tip: Best for showing data over time.")

            elif chart_type == "Scatter Plot":
                sns.scatterplot(data=df, x=x_axis, y=y_axis, ax=ax)
                st.write("💡 Tip: Use this to see if two numbers are related.")

            elif chart_type == "Histogram":
                sns.histplot(data=df, x=x_axis, kde=True, ax=ax)
                st.write("💡 Tip: Shows how often specific values appear.")

            elif chart_type == "Box Plot":
                sns.boxplot(data=df, x=x_axis, y=y_axis, ax=ax)
                st.write("💡 Tip: Great for finding outliers visually.")

            elif chart_type == "Heatmap":
                if len(num_cols) > 1:
                    sns.heatmap(df[num_cols].corr(), annot=True, cmap='coolwarm', ax=ax)
                else:
                    st.error("Need at least 2 numeric columns for a Heatmap!")

            st.pyplot(fig) 

        except Exception as e:
            st.error("This chart needs different data. Try picking a number column for the Y axis.")

        
elif page == "Export":
    st.header("Export Report")
    
    if st.session_state['df'] is None:
        st.warning("Nothing to export yet! Please upload and clean some data.")
    else:
        df = st.session_state['df']
        
        st.subheader("Download Cleaned Dataset")
        col_dl1, col_dl2 = st.columns(2)

        with col_dl1:
            csv_data = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download as CSV",
                data=csv_data,
                file_name="cleaned_data.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col_dl2:
            
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df.to_excel(writer, index=False)
            
            st.download_button(
                label="Download as Excel",
                data=buffer.getvalue(),
                file_name="cleaned_data.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        st.divider()

        st.subheader("Transformation Summary")
        
        import datetime
        import json
        
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")  
        
        if st.session_state['history']:
            report_text = f"DATA TRANSFORMATION REPORT\n"
            report_text += f"Timestamp: {now}\n"
            report_text += f"File: {st.session_state.get('file_name', 'Unknown')}\n"
            report_text += "-"*30 + "\n"
            for i, step in enumerate(st.session_state['history'], 1):
                report_text += f"Step {i}: {step}\n"
            
            recipe_json = json.dumps({
                "timestamp": now,
                "file": st.session_state.get('file_name'),
                "steps": st.session_state['history']
            }, indent=4)

            st.info("Actions performed in this session:")
            for step in st.session_state['history']:
                st.write(f"✅ {step}")

            col_rp1, col_rp2 = st.columns(2)
            with col_rp1:
                st.download_button("Download Text Report", report_text, "report.txt", use_container_width=True)
            with col_rp2:
                st.download_button("Download JSON Recipe", recipe_json, "recipe.json", use_container_width=True)
        else:
            st.info("No transformations recorded yet.")

        st.divider()
        if st.button("Reset Session & Clear Data", type="primary"):
            st.session_state['df'] = None
            st.session_state['history'] = []
            st.rerun()