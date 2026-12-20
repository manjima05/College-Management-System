document.addEventListener("DOMContentLoaded", function () {
  const studentSelect = document.getElementById("id_student");
  const feeStructureSelect = document.getElementById("id_fee_structure");

  if (!studentSelect || !feeStructureSelect) {
    return;
  }

  const apiUrl = studentSelect.dataset.feeStructuresUrl;

  if (!apiUrl) {
    return;
  }

  function resetFeeStructures() {
    feeStructureSelect.innerHTML = "";

    const option = document.createElement("option");
    option.value = "";
    option.textContent = "---------";

    feeStructureSelect.appendChild(option);
  }

  function loadFeeStructures() {
    const studentId = studentSelect.value;

    resetFeeStructures();

    if (!studentId) {
      return;
    }

    fetch(apiUrl + "?student_id=" + encodeURIComponent(studentId))
      .then((response) => {
        if (!response.ok) {
          throw new Error("Unable to load fee structures.");
        }

        return response.json();
      })
      .then((data) => {
        data.fee_structures.forEach((fee) => {
          const option = document.createElement("option");

          option.value = fee.id;

          option.textContent =
            fee.fee_name + " - " + fee.academic_year + " - ₹" + fee.amount;

          feeStructureSelect.appendChild(option);
        });
      })
      .catch((error) => {
        console.error(error);
      });
  }

  studentSelect.addEventListener("change", loadFeeStructures);

  if (studentSelect.value) {
    loadFeeStructures();
  }
});
