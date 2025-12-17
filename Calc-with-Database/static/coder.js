const buttonsEl = document.querySelectorAll("button");

const inputFieldEl = document.getElementById("result");

// const inputFieldE1 = document.getElementById("equation")
for (let i = 0; i < buttonsEl.length; i++) {
  buttonsEl[i].addEventListener("click", () => {
    const buttonValue = buttonsEl[i].textContent;
    if (buttonValue === "C") {
      clearResult();
    } else if (buttonValue === "=") {
      calculateResult();
    } else {
      appendValue(buttonValue);
    }
  });
}

function clearResult() {
  inputFieldEl.value = "";
}

function calculateResult() {
  const equation = inputFieldEl.value;
  try {
    const result = eval(equation);
    inputFieldEl.value = result;
    
    document.getElementById('equation').value = equation;
    document.getElementById('eval').value = result;
    saveToDatabase(equation, result);


  } catch (e) {
    inputFieldEl.value = "Error";
  }
}

function appendValue(buttonValue) {
  inputFieldEl.value += buttonValue;
  //   inputFieldEl.value = inputFieldEl.value + buttonValue;
}

console.log("Script loaded!")

document.getElementById('novalidateForm').addEventListener('submit', async function(event) {
  event.preventDefault();


// use fetch() library to send post request with data
  const formData = new FormData(this);
  const data = Object.fromEntries(formData.entries());

  try {
    const response = await fetch('/calculate', {   //I think this is sending data to endpoint, which would be history and admin page
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(data)
    });

      const result = await response.json();
      document.getElementById('result').innerText = result.message;
  } catch (error) {
      console.error('Error:', error);
      document.getElementById('result').innerText = 'An error occured.';
  }
});
function calculate() {
    try {
        const equation = currentInput;
        const result = eval(currentInput);
        
        if (!isFinite(result)) {
            throw new Error('Invalid calculation');
        }
        
        currentInput = result.toString();
        display.textContent = currentInput;
        
        // Save to database via AJAX
        saveToDatabase(equation, result);
        
    } catch (error) {
        display.textContent = 'Error';
        showMessage('Invalid expression!', 'error');
        setTimeout(() => {
            clearDisplay();
        }, 2000);
    }
}
function saveToDatabase(equation, result) {
    fetch('/calculate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            equation: equation,
            eval: result.toString()
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
        showMessage('Calculation saved!', 'success');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showMessage('Failed to save calculation', 'error');
    });
}