document.addEventListener("DOMContentLoaded", () => {

    // ==========================================
    // DOM ELEMENTS
    // ==========================================

    const tableBody = document.getElementById("studentTableBody");
    const searchInput = document.getElementById("studentSearch");
    const loadingState = document.getElementById("loadingState");
    const emptyState = document.getElementById("emptyState");
    const paginationInfo = document.getElementById("paginationInfo");

    const previousPageBtn = document.getElementById("previousPageBtn");
    const nextPageBtn = document.getElementById("nextPageBtn");

    const studentForm = document.getElementById("studentForm");
    const studentFormCard = document.getElementById("studentFormCard");
    const studentFormTitle = document.getElementById("studentFormTitle");

    const studentIdInput = document.getElementById("studentId");
    const studentNameInput = document.getElementById("studentName");
    const studentEmailInput = document.getElementById("studentEmail");
    const studentCollegeInput = document.getElementById("studentCollege");
    const studentBranchInput = document.getElementById("studentBranch");

    const showAddFormBtn = document.getElementById("showAddFormBtn");
    const saveStudentBtn = document.getElementById("saveStudentBtn");
    const cancelFormBtn = document.getElementById("cancelFormBtn");

    const liveMessage = document.getElementById("liveMessage");

    const canManage = Boolean(showAddFormBtn);


    // ==========================================
    // CSRF PROTECTION
    // ==========================================

    const csrfToken = document.querySelector(
        'meta[name="csrf-token"]'
    )?.getAttribute("content");


    // ==========================================
    // APPLICATION STATE
    // ==========================================

    let currentPage = 1;
    let totalPages = 0;
    let currentSearch = "";
    let searchTimer = null;
    let isEditing = false;
    let messageTimer = null;


    // ==========================================
    // MESSAGE DISPLAY
    // ==========================================

    function showMessage(message, type = "success") {

        if (!liveMessage) return;

        clearTimeout(messageTimer);

        liveMessage.textContent = message;
        liveMessage.className = "live-message " + type;
        liveMessage.style.display = "block";

        messageTimer = setTimeout(() => {
            liveMessage.style.display = "none";
        }, 4000);

    }


    // ==========================================
    // API ERROR HANDLING
    // ==========================================

    async function getErrorMessage(response) {

        try {

            const data = await response.json();

            if (response.status === 401) {
                return data.error || "Please login to perform this action.";
            }

            return (
                data.error ||
                data.message ||
                "Something went wrong. Please try again."
            );

        } catch (error) {

            if (response.status === 401) {
                return "Please login to perform this action.";
            }

            return "Server error. Please try again.";

        }

    }


    // ==========================================
    // LOADING STATE
    // ==========================================

    function setLoading(isLoading) {

        if (loadingState) {
            loadingState.style.display = isLoading ? "block" : "none";
        }

    }


    // ==========================================
    // SAFE TABLE CELL CREATION
    // ==========================================

    function createCell(value) {

        const cell = document.createElement("td");

        cell.textContent = value ?? "";

        return cell;

    }


    // ==========================================
    // LOAD STUDENTS FROM API
    // ==========================================

    async function loadStudents() {

        setLoading(true);

        if (emptyState) {
            emptyState.style.display = "none";
        }

        try {

            const params = new URLSearchParams();

            params.set("page", currentPage);

            if (currentSearch.trim()) {
                params.set("search", currentSearch.trim());
            }

            const response = await fetch(
                `/api/students?${params.toString()}`,
                {
                    method: "GET",
                    headers: {
                        "Accept": "application/json"
                    }
                }
            );

            if (!response.ok) {
                throw new Error(await getErrorMessage(response));
            }

            const data = await response.json();

            const students = data.items || [];

            currentPage = data.page || 1;
            totalPages = data.pages || 0;

            renderStudents(students);

            updatePagination(data);

        } catch (error) {

            showMessage(error.message, "error");

            if (tableBody) {
                tableBody.replaceChildren();
            }

            if (emptyState) {
                emptyState.style.display = "none";
            }

        } finally {

            setLoading(false);

        }

    }


    // ==========================================
    // RENDER STUDENTS
    // ==========================================

    function renderStudents(students) {

        if (!tableBody) return;

        tableBody.replaceChildren();

        if (!students || students.length === 0) {

            if (emptyState) {
                emptyState.style.display = "block";
            }

            return;

        }

        if (emptyState) {
            emptyState.style.display = "none";
        }

        students.forEach(student => {

            const row = document.createElement("tr");

            row.appendChild(createCell(student.id));
            row.appendChild(createCell(student.name));
            row.appendChild(createCell(student.email));
            row.appendChild(createCell(student.college));
            row.appendChild(createCell(student.branch));

            if (canManage) {

                const actionCell = document.createElement("td");

                const editButton = document.createElement("button");

                editButton.type = "button";
                editButton.textContent = "Edit";
                editButton.className = "action-btn edit-btn";

                editButton.addEventListener("click", () => {
                    editStudent(student.id);
                });


                const deleteButton = document.createElement("button");

                deleteButton.type = "button";
                deleteButton.textContent = "Delete";
                deleteButton.className = "action-btn delete-btn";

                deleteButton.addEventListener("click", () => {
                    deleteStudent(student.id);
                });

                actionCell.appendChild(editButton);
                actionCell.appendChild(deleteButton);

                row.appendChild(actionCell);

            }

            tableBody.appendChild(row);

        });

    }


    // ==========================================
    // UPDATE PAGINATION
    // ==========================================

    function updatePagination(data) {

        const page = data.page || 1;
        const pages = data.pages || 0;
        const total = data.total || 0;

        if (paginationInfo) {

            paginationInfo.textContent =
                `Page ${page} of ${pages} | Total students: ${total}`;

        }

        if (previousPageBtn) {
            previousPageBtn.disabled = page <= 1;
        }

        if (nextPageBtn) {
            nextPageBtn.disabled = pages === 0 || page >= pages;
        }

    }


    // ==========================================
    // SEARCH WITH 300ms DEBOUNCE
    // ==========================================

    if (searchInput) {

        searchInput.addEventListener("input", () => {

            clearTimeout(searchTimer);

            searchTimer = setTimeout(() => {

                currentSearch = searchInput.value.trim();

                currentPage = 1;

                loadStudents();

            }, 300);

        });

    }


    // ==========================================
    // PREVIOUS PAGE
    // ==========================================

    if (previousPageBtn) {

        previousPageBtn.addEventListener("click", () => {

            if (currentPage > 1) {

                currentPage--;

                loadStudents();

            }

        });

    }


    // ==========================================
    // NEXT PAGE
    // ==========================================

    if (nextPageBtn) {

        nextPageBtn.addEventListener("click", () => {

            if (currentPage < totalPages) {

                currentPage++;

                loadStudents();

            }

        });

    }


    // ==========================================
    // RESET FORM
    // ==========================================

    function resetForm() {

        if (studentForm) {
            studentForm.reset();
        }

        if (studentIdInput) {
            studentIdInput.value = "";
        }

        isEditing = false;

        if (studentFormTitle) {
            studentFormTitle.textContent = "Add New Student";
        }

        if (saveStudentBtn) {
            saveStudentBtn.textContent = "Save Student";
            saveStudentBtn.disabled = false;
        }

    }


    // ==========================================
    // OPEN ADD STUDENT FORM
    // ==========================================

    if (showAddFormBtn) {

        showAddFormBtn.addEventListener("click", () => {

            resetForm();

            if (studentFormCard) {

                studentFormCard.style.display = "block";

                studentFormCard.scrollIntoView({
                    behavior: "smooth"
                });

            }

        });

    }


    // ==========================================
    // CLOSE FORM
    // ==========================================

    if (cancelFormBtn) {

        cancelFormBtn.addEventListener("click", () => {

            resetForm();

            if (studentFormCard) {
                studentFormCard.style.display = "none";
            }

        });

    }


    // ==========================================
    // EDIT STUDENT
    // ==========================================

    async function editStudent(id) {

        try {

            const response = await fetch(`/api/students/${id}`, {
                method: "GET",
                headers: {
                    "Accept": "application/json"
                }
            });

            if (!response.ok) {
                throw new Error(await getErrorMessage(response));
            }

            const data = await response.json();

            const student = data.student;

            if (!student) {
                throw new Error("Student details not found.");
            }

            isEditing = true;

            studentIdInput.value = student.id;
            studentNameInput.value = student.name || "";
            studentEmailInput.value = student.email || "";
            studentCollegeInput.value = student.college || "";
            studentBranchInput.value = student.branch || "";

            if (studentFormTitle) {
                studentFormTitle.textContent = "Edit Student";
            }

            if (saveStudentBtn) {
                saveStudentBtn.textContent = "Update Student";
            }

            if (studentFormCard) {

                studentFormCard.style.display = "block";

                studentFormCard.scrollIntoView({
                    behavior: "smooth"
                });

            }

        } catch (error) {

            showMessage(error.message, "error");

        }

    }


    // ==========================================
    // ADD / UPDATE STUDENT
    // ==========================================

    if (studentForm) {

        studentForm.addEventListener("submit", async (event) => {

            event.preventDefault();

            if (!canManage) {
                showMessage("Please login to manage students.", "error");
                return;
            }

            if (!csrfToken) {
                showMessage(
                    "Security token missing. Please refresh the page.",
                    "error"
                );
                return;
            }

            const studentData = {

                name: studentNameInput.value.trim(),

                email: studentEmailInput.value.trim(),

                college: studentCollegeInput.value.trim(),

                branch: studentBranchInput.value.trim()

            };

            const studentId = studentIdInput.value;

            const editingNow = isEditing;

            const url = editingNow
                ? `/api/students/${studentId}`
                : "/api/students";

            const method = editingNow ? "PUT" : "POST";

            try {

                saveStudentBtn.disabled = true;

                saveStudentBtn.textContent = "Saving...";

                const response = await fetch(url, {

                    method: method,

                    headers: {
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                        "X-CSRFToken": csrfToken
                    },

                    body: JSON.stringify(studentData)

                });

                if (!response.ok) {
                    throw new Error(await getErrorMessage(response));
                }

                const data = await response.json();

                showMessage(
                    data.message ||
                    (editingNow
                        ? "Student updated successfully."
                        : "Student added successfully.")
                );

                resetForm();

                if (studentFormCard) {
                    studentFormCard.style.display = "none";
                }

                currentPage = 1;

                await loadStudents();

            } catch (error) {

                showMessage(error.message, "error");

            } finally {

                if (saveStudentBtn) {

                    saveStudentBtn.disabled = false;

                    saveStudentBtn.textContent = isEditing
                        ? "Update Student"
                        : "Save Student";

                }

            }

        });

    }


    // ==========================================
    // DELETE STUDENT
    // ==========================================

    async function deleteStudent(id) {

        if (!canManage) {
            showMessage("Please login to delete students.", "error");
            return;
        }

        if (!csrfToken) {
            showMessage(
                "Security token missing. Please refresh the page.",
                "error"
            );
            return;
        }

        const confirmed = confirm(
            "Are you sure you want to delete this student?"
        );

        if (!confirmed) return;

        try {

            const response = await fetch(
                `/api/students/${id}`,
                {
                    method: "DELETE",
                    headers: {
                        "Accept": "application/json",
                        "X-CSRFToken": csrfToken
                    }
                }
            );

            if (!response.ok) {
                throw new Error(await getErrorMessage(response));
            }

            showMessage("Student deleted successfully.");

            await loadStudents();

        } catch (error) {

            showMessage(error.message, "error");

        }

    }


    // ==========================================
    // INITIAL PAGE LOAD
    // ==========================================

    loadStudents();

});