import streamlit as st

st.title('Nested buttons Examples')
if "show_second_button" not in st.session_state:
  st.session_state.show_second_button =False
if st.button("First Button"):
  st.session_state.show_second_button=True
  st.write('Revealed')

if st.session_state.show_second_button:
  
  if st.button("Second Button"):
   st.write('Revealed')