## AI Tools Used
- **Model**: Gemini 3 Flash
- **Purpose**: Code structure assistance, debugging session state, and documentation drafting.

## Manual Verifications (Human-in-the-loop)
1. **Logic Check**: I manually verified that the `st.session_state` correctly stores data across different pages[cite: 143].
2. **Formula Accuracy**: I checked the math for the **Z-Score** and **IQR outlier detection** to ensure they follow standard statistical rules[cite: 94, 103].
3. **UI Testing**: I manually tested the "Reset Session" button to ensure it clears all cached data as required[cite: 43].
4. **Safety**: I added try-except blocks to prevent the app from crashing when a user uploads an empty file[cite: 145].