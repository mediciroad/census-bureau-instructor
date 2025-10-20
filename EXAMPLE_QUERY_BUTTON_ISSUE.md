# Example Query Button Issue - Technical Documentation

## 🐛 Problem Summary

**Issue:** When users click example query buttons in the Streamlit app, the text area does not populate with the selected example query.

**Affected Components:**
- Natural Language Query tab - "💡 Example Queries" buttons
- Visualization tab - "💡 Example Visualization Queries" buttons

**Current Status:** ❌ Not Working

---

## 🔍 Root Cause Analysis

### The Session State Variable Mismatch

The problem occurs due to a conflict between two different session state variables:

#### **Text Area Widget (Line 604-610)**
```python
query = st.text_area(
    "Describe what Census data you want:",
    value=st.session_state.get('query', ''),      # ← Reads from 'query'
    placeholder="...",
    height=100,
    key="query_input"                              # ← Creates 'query_input' in session state
)
```

#### **Example Button Handler (Line 627-629)**
```python
for i, example in enumerate(examples, 1):
    if st.button(f"Example {i}: {example[:50]}...", key=f"example_{i}"):
        st.session_state.query = example           # ← Sets 'query'
        st.rerun()                                 # ← Triggers page refresh
```

### The Conflict

**Two separate session state variables exist:**

1. **`st.session_state.query_input`** 
   - Automatically created by Streamlit when `key="query_input"` is set
   - This is what the text area actually displays
   - Controlled by the widget itself

2. **`st.session_state.query`**
   - Manually created variable
   - Set by the example buttons
   - Has no connection to the text area widget

**What happens when you click an example button:**

1. ✅ Button executes: `st.session_state.query = example`
2. ✅ Page reruns: `st.rerun()`
3. ⏳ Text area re-renders with `value=st.session_state.get('query', '')`
4. ❌ **BUT** Streamlit ignores this because the widget has `key="query_input"`
5. ❌ Text area displays `st.session_state.query_input` (unchanged) instead of `st.session_state.query` (new value)

---

## 📚 Streamlit Widget State Behavior

### How Streamlit `key` Parameter Works

When you assign a `key` to a widget:

```python
st.text_area("Label", value=some_value, key="my_key")
```

Streamlit automatically:
1. Creates `st.session_state.my_key`
2. Binds the widget to this session state variable
3. **Ignores the `value` parameter on subsequent reruns**
4. Uses `st.session_state.my_key` as the single source of truth

### The `value` Parameter Limitation

The `value` parameter only works for the **initial render**:
- First time: `value` sets the initial display
- Subsequent renders: Widget reads from `st.session_state.<key>` instead

This is why setting `st.session_state.query` has no effect - the widget isn't looking at that variable!

---

## 🚫 Why Direct Modification Fails

**Attempt 1: Directly set the widget's key**
```python
if st.button(...):
    st.session_state.query_input = example  # ❌ FAILS!
    st.rerun()
```

**Error:**
```
StreamlitAPIException: `st.session_state.query_input` cannot be modified 
after the widget with key `query_input` is instantiated.
```

**Why:** Streamlit locks widget-bound session state variables after widget creation to prevent conflicts.

---

## ✅ Working Solution (from local version)

The key insight from your working local version is that the **exact same code pattern exists**, which suggests the issue may not be the code itself but rather:

1. **Module loading differences** - Different import paths causing different widget behavior
2. **Streamlit version differences** - Different Streamlit versions may handle this differently
3. **Session state initialization timing** - When/how session state is initialized

### Your Local Working Code Pattern:
```python
# Text area
query = st.text_area(
    "Describe what Census data you want:",
    value=st.session_state.get('query', ''),
    ...
    key="query_input"
)

# Sync mechanism
if query != st.session_state.get('query', ''):
    st.session_state.query = query

# Example buttons
if st.button(...):
    st.session_state.query = example
    st.rerun()
```

This **should** work because:
1. Text area reads initial value from `st.session_state.query`
2. When button sets `st.session_state.query = example` and reruns
3. Text area should re-initialize with new value

---

## 🎯 Alternative Solutions

### **Option 1: Remove the `key` Parameter**
```python
query = st.text_area(
    "Describe what Census data you want:",
    value=st.session_state.get('query', ''),
    # NO key parameter
)

if st.button(...):
    st.session_state.query = example
    st.rerun()
```
**Pros:** Simple, direct control  
**Cons:** Loses widget state management benefits

### **Option 2: Use `st.experimental_rerun()` with delay**
```python
if st.button(...):
    st.session_state.query = example
    time.sleep(0.1)  # Small delay
    st.rerun()
```
**Pros:** May help with timing issues  
**Cons:** Hacky, not guaranteed

### **Option 3: Two-Step State Transfer (What I attempted)**
```python
# Before text area
if st.button(...):
    st.session_state.selected_example = example
    st.rerun()

# Text area
query = st.text_area(
    "...",
    value=st.session_state.pop('selected_example', '')
)
```
**Pros:** Clean separation, no conflicts  
**Cons:** More complex, requires revert to original after

### **Option 4: Form-based approach**
```python
with st.form("query_form"):
    query = st.text_area("...")
    submitted = st.form_submit_button("Submit")
```
**Pros:** Explicit submission control  
**Cons:** Changes UX significantly

---

## 🔬 Debugging Checklist

To debug why your local version works but Replit doesn't:

- [ ] **Streamlit version comparison**
  - Local: `streamlit --version`
  - Replit: Currently v1.50.0

- [ ] **Python path comparison**
  - Local: How `src/` is added to path
  - Replit: `sys.path.append('census-instructor-llm/src')`

- [ ] **Import structure**
  - Local: `from src.X import...`
  - Replit: `from X import...`

- [ ] **Session state initialization timing**
  - When is `st.session_state.query` first created?

- [ ] **Widget render order**
  - Are example buttons before or after text area?

---

## 📝 Current State

**File:** `streamlit_app_enhanced.py`

**Natural Language Query Tab (Lines 604-633):**
- Text area: Uses `key="query_input"`, reads `value=st.session_state.get('query', '')`
- Example buttons: Set `st.session_state.query = example`
- **Status:** ❌ Variable mismatch, buttons don't populate text area

**Visualization Tab (Lines 720-738):**
- Text area: Uses `key="viz_query_input"`, reads `value=st.session_state.viz_query`
- Example buttons: Set `st.session_state.viz_query = example`
- **Status:** ❌ Same pattern, same issue

---

## 🎯 Recommended Next Steps

1. **Verify Streamlit version** on both local and Replit
2. **Test without the `key` parameter** to confirm it's the root cause
3. **Check if import path affects widget behavior** (unlikely but possible)
4. **Consider that your local version might work due to caching** - try clearing local Streamlit cache
5. **Check for any `.streamlit/config.toml` differences** between local and Replit

---

## 💡 Why This Matters

This is a fundamental Streamlit widget state management issue that affects user experience:
- Users expect example buttons to populate inputs
- Current behavior: clicking does nothing (confusing)
- Desired behavior: clicking populates text area (intuitive)

The solution requires understanding Streamlit's internal widget state lifecycle and session state management patterns.

---

**Created:** October 20, 2025  
**Status:** Documented, not yet fully resolved  
**Impact:** User experience - example queries not functional
