// Load Lucide icons
lucide.createIcons();

// Your existing toggle code stays the same
const modal = document.getElementById("authModal");
const openBtn = document.getElementById("openModal");
const closeBtn = document.getElementById("closeModal");
const signupForm = document.getElementById("signupForm");
const signinForm = document.getElementById("signinForm");
const formTitle = document.getElementById("formTitle");

const toSignin = document.getElementById("toSignin");
const toSignup = document.getElementById("toSignup");

// Open modal with Sign Up
if (openBtn) {
  openBtn.onclick = () => {
    modal.style.display = "flex";
    signupForm.classList.add("active");
    signinForm.classList.remove("active");
    formTitle.textContent = "Sign Up";
  };
}

// Close modal
if (closeBtn) {
  closeBtn.onclick = () => modal.style.display = "none";
}
window.onclick = (e) => { if (e.target === modal) modal.style.display = "none"; };

// Switch to Sign In
if (toSignin) {
  toSignin.onclick = () => {
    signupForm.classList.remove("active");
    signinForm.classList.add("active");
    formTitle.textContent = "Sign In";
  };
}

// Switch to Sign Up
if (toSignup) {
  toSignup.onclick = () => {
    signinForm.classList.remove("active");
    signupForm.classList.add("active");
    formTitle.textContent = "Sign Up";
  };
}

// Handle Sign Up Form Submission
if (signupForm) {
  const signupFormInputs = signupForm.querySelectorAll('input');
  const signupButton = signupForm.querySelector('button');

  if (signupButton) {
    signupButton.onclick = async (e) => {
      e.preventDefault();
      
      const fullName = signupFormInputs[0].value.trim();
      const email = signupFormInputs[1].value.trim();
      const password = signupFormInputs[2].value;
      const confirmPassword = signupFormInputs[3].value;
      const phone = signupFormInputs[4].value.trim();
      const height = signupFormInputs[5].value;
      const weight = signupFormInputs[6].value;

      if (!fullName || !email || !password || !confirmPassword || !phone || !height || !weight) {
        alert('Please fill in all fields!');
        return;
      }

      if (password !== confirmPassword) {
        alert('Passwords do not match!');
        return;
      }

      if (password.length < 6) {
        alert('Password must be at least 6 characters long!');
        return;
      }

      signupButton.disabled = true;
      signupButton.textContent = 'Registering...';

      const formData = new FormData();
      formData.append('full_name', fullName);
      formData.append('email', email);
      formData.append('password', password);
      formData.append('confirm_password', confirmPassword);
      formData.append('phone', phone);
      formData.append('height', height);
      formData.append('weight', weight);

      try {
        const response = await fetch('/register', {
          method: 'POST',
          body: formData
        });

        if (response.redirected) {
          window.location.href = response.url;
        } else if (response.ok) {
          window.location.href = '/dashboard';
        } else {
          alert('Registration failed. Email might already be registered.');
        }
      } catch (error) {
        console.error('Error:', error);
        alert('Network error. Please check your connection.');
      } finally {
        signupButton.disabled = false;
        signupButton.textContent = 'Register';
      }
    };
  }
}

// Handle Sign In Form Submission
if (signinForm) {
  const signinFormInputs = signinForm.querySelectorAll('input');
  const signinButton = signinForm.querySelector('button');

  if (signinButton) {
    signinButton.onclick = async (e) => {
      e.preventDefault();
      
      const email = signinFormInputs[0].value.trim();
      const password = signinFormInputs[1].value;

      if (!email || !password) {
        alert('Please fill in all fields!');
        return;
      }

      signinButton.disabled = true;
      signinButton.textContent = 'Logging in...';

      const formData = new FormData();
      formData.append('email', email);
      formData.append('password', password);

      try {
        const response = await fetch('/login', {
          method: 'POST',
          body: formData
        });

        if (response.redirected) {
          window.location.href = response.url;
        } else if (response.ok) {
          window.location.href = '/dashboard';
        } else {
          alert('Invalid email or password!');
        }
      } catch (error) {
        console.error('Error:', error);
        alert('Network error. Please check your connection.');
      } finally {
        signinButton.disabled = false;
        signinButton.textContent = 'Login';
      }
    };
  }
}

// BMI Calculator
function calculateBMI() {
  let weight = document.getElementById("bmi-weight").value;
  let height = document.getElementById("bmi-height").value;

  if (weight > 0 && height > 0) {
    let bmi = (weight / ((height / 100) ** 2)).toFixed(1);
    let resultText = "";
    let recommendation = "";
    let note = "Important Note: BMI is a general indicator. Consult with healthcare professionals for personalized advice.";

    if (bmi < 18.5) {
      resultText = "Underweight (" + bmi + ")";
      recommendation = "Recommendation: Increase nutrient-rich foods and consult a healthcare provider for healthy weight gain.";
    } else if (bmi >= 18.5 && bmi <= 24.9) {
      resultText = "Normal weight (" + bmi + ")";
      recommendation = "Recommendation: Great job! Maintain your current lifestyle with regular exercise and balanced nutrition.";
    } else if (bmi >= 25 && bmi <= 29.9) {
      resultText = "Overweight (" + bmi + ")";
      recommendation = "Recommendation: Consider adopting a more active lifestyle and monitoring diet to maintain a healthy balance.";
    } else {
      resultText = "Obese (" + bmi + ")";
      recommendation = "Recommendation: Seek professional medical advice for weight management and lifestyle adjustments.";
    }

    document.getElementById("bmi-result").innerText = resultText;
    document.getElementById("bmi-recommendation").innerText = recommendation;
    document.getElementById("bmi-note").innerText = note;

  } else {
    document.getElementById("bmi-result").innerText = "Please enter valid values.";
    document.getElementById("bmi-recommendation").innerText = "";
    document.getElementById("bmi-note").innerText = "";
  }
}

// ==================== FIXED: SAVE NOTE ====================
async function saveNote() {
  const title = document.getElementById("noteTitle").value.trim();
  const content = document.getElementById("noteContent").value.trim();

  if (!title || !content) {
    alert("Please enter both title and content!");
    return;
  }

  const formData = new FormData();
  formData.append("title", title);
  formData.append("content", content);

  try {
    const response = await fetch("/save_note", {
      method: "POST",
      body: formData
    });

    const result = await response.json();

    if (result.success) {
      alert("✅ Note saved successfully!");
      document.getElementById("noteTitle").value = "";
      document.getElementById("noteContent").value = "";
      location.reload();
    } else {
      alert("❌ " + result.message);
    }
  } catch (err) {
    console.error("Error:", err);
    alert("Network error!");
  }
}

// ==================== FIXED: SAVE IMAGE ====================
async function saveImage() {
  const fileInput = document.getElementById("imageUpload");
  const titleInput = document.getElementById("imageTitle");

  if (!fileInput.files.length) {
    alert("Please select an image!");
    return;
  }

  if (!titleInput.value.trim()) {
    alert("Please enter a title!");
    return;
  }

  const formData = new FormData();
  formData.append("image", fileInput.files[0]);
  formData.append("title", titleInput.value.trim());

  try {
    const response = await fetch("/save_image", {
      method: "POST",
      body: formData,
    });

    const result = await response.json();

    if (result.success) {
      alert("✅ Image uploaded successfully!");
      titleInput.value = "";
      fileInput.value = "";
      location.reload();
    } else {
      alert("❌ Error: " + (result.message || "Error uploading image!"));
    }
  } catch (err) {
    console.error("Error:", err);
    alert("Network error!");
  }
}

// ==================== FIXED: DELETE NOTE ====================
async function deleteNote(noteId) {
  if (!confirm("Delete this note?")) return;

  try {
    const response = await fetch(`/delete_note/${noteId}`, {
      method: "DELETE",
    });

    const result = await response.json();

    if (result.success) {
      alert("🗑️ Note deleted successfully!");
      location.reload();
    } else {
      alert("❌ Error: " + (result.message || "Error deleting note!"));
    }
  } catch (err) {
    console.error("Error:", err);
    alert("Network error!");
  }
}

// ==================== FIXED: DELETE IMAGE ====================
async function deleteImage(imageId) {
  if (!confirm("Delete this image?")) return;

  try {
    const response = await fetch(`/delete_image/${imageId}`, {
      method: "DELETE",
    });

    const result = await response.json();

    if (result.success) {
      alert("🗑️ Image deleted successfully!");
      location.reload();
    } else {
      alert("❌ Error: " + (result.message || "Error deleting image!"));
    }
  } catch (err) {
    console.error("Error:", err);
    alert("Network error!");
  }
}

// ==================== FIXED: MODAL FUNCTIONS ====================
function openNoteModal(title, content) {
  const modal = document.getElementById('noteModal');
  if (!modal) return;
  
  const modalTitle = modal.querySelector('#noteTitle');
  const modalContent = modal.querySelector('#noteContent');
  
  if (modalTitle && modalContent) {
    modalTitle.textContent = title;
    modalContent.textContent = content;
    modal.style.display = 'flex';
  }
}

function closeNoteModal() {
  const modal = document.getElementById('noteModal');
  if (modal) {
    modal.style.display = 'none';
  }
}

function openImageModal(title, imageUrl) {
  const modal = document.getElementById('imageModal');
  if (!modal) return;
  
  const modalTitle = modal.querySelector('#imageModalTitle');
  const modalImage = modal.querySelector('#modalImage');
  
  if (modalTitle && modalImage) {
    modalTitle.textContent = title;
    modalImage.src = imageUrl;
    modal.style.display = 'flex';
  }
}

function closeImageModal() {
  const modal = document.getElementById('imageModal');
  if (modal) {
    modal.style.display = 'none';
  }
}

// ==================== EVENT LISTENERS ====================
document.addEventListener('DOMContentLoaded', function() {
  
  // Handle note item clicks
  document.querySelectorAll('.note-item').forEach(item => {
    item.addEventListener('click', function(e) {
      // Don't open modal if clicking delete button
      if (e.target.classList.contains('delete-btn') || e.target.closest('.delete-btn')) {
        return;
      }
      const title = this.dataset.title;
      const content = this.dataset.content;
      openNoteModal(title, content);
    });
  });

  // Handle image item clicks
  document.querySelectorAll('.image-item').forEach(item => {
    item.addEventListener('click', function(e) {
      // Don't open modal if clicking delete button
      if (e.target.classList.contains('delete-btn') || e.target.closest('.delete-btn')) {
        return;
      }
      const title = this.dataset.title;
      const imageUrl = this.dataset.imageUrl;
      openImageModal(title, imageUrl);
    });
  });

  // Handle all delete button clicks for notes
  document.querySelectorAll('.note-item .delete-btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.stopPropagation();
      const parent = this.closest('.note-item');
      const id = parent.dataset.id;
      deleteNote(id);
    });
  });

  // Handle all delete button clicks for images
  document.querySelectorAll('.image-item .delete-btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.stopPropagation();
      const parent = this.closest('.image-item');
      const id = parent.dataset.id;
      deleteImage(id);
    });
  });

  // Close modals on outside click
  document.getElementById('noteModal')?.addEventListener('click', function(e) {
    if (e.target === this) {
      closeNoteModal();
    }
  });

  document.getElementById('imageModal')?.addEventListener('click', function(e) {
    if (e.target === this) {
      closeImageModal();
    }
  });
});

// Close modals on ESC key
document.addEventListener('keydown', function(e) {
  if (e.key === 'Escape') {
    closeNoteModal();
    closeImageModal();
  }
});

// Goals functionality
async function loadGoals() {
  const container = document.querySelector(".goals-section");
  if (!container) return;

  try {
    const response = await fetch("/get-goals");
    const data = await response.json();

    if (!data.success || !data.goals.length) {
      container.innerHTML = `
        <div class="empty-goals">
          <p>No goals found. Start your fitness journey now!</p>
        </div>`;
      return;
    }

    container.innerHTML = data.goals.map(goal => `
      <div class="goal-card">
        <h3>${goal.goal_title}</h3>
        <p>🏋️ Type: ${goal.goal_type || 'N/A'}</p>
        <p>🔥 Intensity: ${goal.intensity}</p>
        <p>⏳ Duration: ${goal.duration_weeks} weeks</p>
        <button onclick="viewGoal('${goal._id}')">View Details</button>
      </div>
    `).join("");

  } catch (err) {
    console.error(err);
    container.innerHTML = `<p class="error">Error loading goals. Please try again.</p>`;
  }
}

// Review rating function
function setRating(n) {
  document.getElementById('rating-value').value = n;
}

// Our Aim page accordion
document.querySelectorAll(".ouraim-page .ouraim-section").forEach(section => {
  const btn = section.querySelector(".ouraim-icon-btn");
  if (btn) {
    section.addEventListener("click", () => {
      document.querySelectorAll(".ouraim-page .ouraim-section").forEach(s => {
        if(s !== section) {
          s.classList.remove("open");
          const plusIcon = s.querySelector(".ouraim-icon-btn");
          if (plusIcon) {
            plusIcon.innerHTML = '<i data-lucide="plus"></i>';
          }
        }
      });

      section.classList.toggle("open");
      const isOpen = section.classList.contains("open");
      btn.innerHTML = isOpen
        ? '<i data-lucide="minus"></i>'
        : '<i data-lucide="plus"></i>';

      lucide.createIcons();
    });
  }
});

// Scroll reveal
const observer = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if(entry.isIntersecting){
      entry.target.classList.add("appear");
    }
  });
}, { threshold: 0.2 });

document.querySelectorAll(".ouraim-page .ouraim-section").forEach(el => observer.observe(el));

// Parallax numbers
window.addEventListener('scroll', () => {
  document.querySelectorAll('.ouraim-page .ouraim-number').forEach(num => {
    const section = num.closest('.ouraim-section');
    if (section) {
      const rect = section.getBoundingClientRect();
      const offset = rect.top * 0.15;
      num.style.transform = `translateY(calc(-50% + ${offset}px))`;
    }
  });
});