document.addEventListener("DOMContentLoaded", function () {
  console.log("✅ Dashboard.js loaded");
  const form = document.getElementById("askForm");
  const section = document.getElementById("responseSection");
  const backBtn = document.getElementById("backBtn"); 
  const logoutBtn = document.getElementById("logoutBtn");
  const logoutMain = document.getElementById("logoutMain");
  const logoutTop = document.getElementById("logoutTop"); 
  const homeLink = backBtn?.querySelector('a[href="/dashboard/"]');
 

  if (!form) {
    console.error("❌ askForm सापडला नाही!");
    return;
  }

  form.onsubmit = function (e) {
    e.preventDefault();

    const query = document.getElementById("query").value.trim();
    const csrf_token = document.querySelector('[name=csrfmiddlewaretoken]').value;
    if (!query) return;

    fetch("/ask/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrf_token
      },
      body: JSON.stringify({ query: query })
    })
      .then(response => response.json())
      .then(data => {
        console.log("📦 Full response from /ask/:", data);
        
        section.innerHTML = "";

                // 👉 Intent आलं की
        logoutMain.classList.add("hidden");   // 🔴 Main logout hide
        backBtn.classList.remove("hidden");   // 🟢 Home+LogoutTop दिसवा

        const resp = data.response;
        console.log("DEBUG Response:", resp); 


        // ✅ Corrected sugar intent handling
        // --- SUGAR (free sugar) ---
        if (resp?.type === "sugar_status") {
          //console.log("UI: sugar_status resp", resp);



          const section = document.getElementById("responseSection");
          const status = resp.status || {};
          const history = Array.isArray(resp.history) ? resp.history : (resp.history?.data || []);

          let html = `<div class="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">`;

          html += `<div class="bg-white p-4 rounded-xl shadow border border-green-300">
            <h2 class="text-xl font-bold text-green-700 mb-2">🍚 साखर माहिती</h2>`;

          if (status.eligible) {
            html += `<p class="text-green-800 font-semibold">✅ आपण मोफत साखरेस पात्र आहात.</p>
              <ul class="list-disc pl-6 text-gray-800 mt-2">
                <li>मंजूर: ${status.alloted} किलो</li>
                <li>उचललेली: ${status.lifted} किलो</li>
                <li>शिल्लक: ${status.balance} किलो</li>
              </ul>`;
          } else {
            const formattedReason = (status.reason || "कारण उपलब्ध नाही").replace(/\n/g, "<br>");
            html += `<p class="text-red-700 font-semibold">❌ पात्र नाही कारण:<br>${formattedReason}</p>`;
          }
          html += `</div>`;

          html += `<div class="bg-white p-4 rounded-xl shadow border border-indigo-300">
            <h2 class="text-xl font-bold text-indigo-700 mb-2">📜 साखर उचल इतिहास</h2>`;

          if (history.length > 0) {
            html += `<ul class="space-y-2 text-gray-800">`;
            history.forEach((entry) => {
              html += `<li class="border-b pb-2">
                <span class="font-semibold">📅 ${entry.date}</span> — ${entry.qty}
                (${entry.to}${entry.relation ? ' - ' + entry.relation : ''})
              </li>`;
            });
            html += `</ul>`;
          } else {
            html += `<p class="text-sm text-gray-500">📭 उचल इतिहास उपलब्ध नाही.</p>`;
          }

          html += `</div></div>`;
          section.innerHTML = html;

          // ✅ Back & Logout buttons दिसावेत म्हणून
          //document.getElementById("backBtn").classList.remove("hidden");
          // ✅ Home + Logout दोन्ही दाखव
          //const backBtn = document.getElementById("backBtn");
          if (backBtn) backBtn.classList.remove("hidden");
          if (logoutBtn) logoutBtn.classList.add("hidden");
          if (logoutMain) logoutMain.classList.add("hidden");

          return;   // fallback कडे जाऊ नये
        }

        // ✅ resetToHome() कॉल केल्यावर पुन्हा सुरुवातीसारखं करा
        function resetToHome() {
          const section = document.getElementById("responseSection");
          section.innerHTML = "";

          const backBtn = document.getElementById("backBtn");
          const logoutBtn = document.getElementById("logoutBtn");
          const logoutMain = document.getElementById("logoutMain");

          if (backBtn) backBtn.classList.add("hidden");   // Home+Logout लपवा
          if (logoutBtn) logoutBtn.classList.remove("hidden"); // फक्त Logout दाखवा
          if (logoutMain) logoutMain.classList.remove("hidden");
        }



        if (data.response?.type === "tonnage") {
            const tonnageData = data.response.data;

            const grouped = {};
            tonnageData.forEach(entry => {
                const seasonName = entry.season_name || "हंगाम माहिती नाही";
                const seenTrips = new Set();

                entry.details = entry.details.filter(trip => {
                    const uniqueKey = `${trip.trip_no}_${trip.farmer_cd}`;
                    if (seenTrips.has(uniqueKey)) {
                        return false;
                    }
                    seenTrips.add(uniqueKey);
                    return trip.farmer_cd === entry.farmer_cd;
                });

                entry.total_trips = entry.details.length;
                entry.total = entry.details.reduce((sum, t) => sum + (t.net_wt || 0), 0);

                if (!grouped[seasonName]) {
                    grouped[seasonName] = { plots: [], totalTrips: 0, totalWeight: 0 };
                }
                grouped[seasonName].plots.push(entry);
                grouped[seasonName].totalTrips += entry.total_trips;
                grouped[seasonName].totalWeight += entry.total;
            });

            const seasonHeaderColors = [
                "from-pink-100 to-pink-50 text-pink-800",
                "from-blue-100 to-blue-50 text-blue-800",
                "from-green-100 to-green-50 text-green-800",
                "from-yellow-100 to-yellow-50 text-yellow-800",
                "from-purple-100 to-purple-50 text-purple-800",
                "from-orange-100 to-orange-50 text-orange-800",
              ];

            const cardColors = [
                "bg-pink-50 border-pink-200",
                "bg-blue-50 border-blue-200",
                "bg-green-50 border-green-200",
                "bg-yellow-50 border-yellow-200",
                "bg-purple-50 border-purple-200"
            ];

            let html = "";
            Object.keys(grouped)
            .sort((a,b)=>{

              const yearA = parseInt(a.split('-')[0]);
              const yearB = parseInt(b.split('-')[0]);

              return yearB - yearA;

            })
            .forEach((season, sIndex) => {
                const accordionId = `accordion_${sIndex}`;
                const iconId = `icon_${sIndex}`;
                const headerColor = seasonHeaderColors[sIndex % seasonHeaderColors.length];

                html += `
                    <div class="mb-6 border rounded shadow overflow-hidden">
                        <div class="bg-gradient-to-r ${headerColor} px-4 py-2 font-bold cursor-pointer 
                                    flex justify-between items-center"
                            onclick="toggleAccordion('${accordionId}', '${iconId}')">
                            <span>${season}</span>
                            <span>
                              ट्रिप्स: <b>${grouped[season].totalTrips}</b> &nbsp; 
                              टनेज: <b>${grouped[season].totalWeight.toFixed(3)}</b> टन
                            </span>
                            <span id="${iconId}" class="ml-2 transition-transform duration-300">▼</span>
                        </div>
                        <div id="${accordionId}" class="p-4 hidden space-y-4">
                `;

                grouped[season].plots.forEach((plot, index) => {
                    const cardColor = cardColors[index % cardColors.length];
                    html += `
                        <div class="rounded-lg border ${cardColor} shadow-sm p-4">
                            <h3 class="text-md font-bold text-gray-800 mb-1">
                                📑 नोंद क्रमांक: ${index + 1}
                            </h3>
                            <p class="text-gray-700 text-sm">
                                प्लॉट: ${plot.plot} | सर्वे नं: ${plot.serveno || "माहिती नाही"} |
                                क्षेत्र: ${plot.area} एकर | जात: ${plot.category} | प्रकार: ${plot.type} |
                                लागण तारीख: ${plot.lagan_date}
                            </p>
                            <p class="font-semibold text-green-700 mt-2">
                                एकूण टनेज: ${plot.total.toFixed(3)} टन
                            </p>

                            <details class="mt-3">
                                <summary class="cursor-pointer text-blue-700 font-semibold">🚚 ट्रिप माहिती</summary>
                                <div class="overflow-x-auto mt-3">
                                    <table class="w-full text-sm border-collapse rounded-lg overflow-hidden">
                                        <thead class="bg-sky-50 text-gray-800">
                                            <tr>
                                                <th class="p-2 border">अ.नं.</th>
                                                <th class="p-2 border">ट्रिप नं.</th>
                                                <th class="p-2 border">तारीख</th>
                                                <th class="p-2 border">वजन (टन)</th>
                                                <th class="p-2 border">वाहन प्रकार</th>
                                                <th class="p-2 border">वाहतूकदार</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                    `;

                    plot.details.forEach((trip, tIndex) => {
                        const vtype = String(trip.vehicletype_cd || "");
                        const transporterOrHarvester = (["4", "5"].includes(vtype)) ? trip.harvester || "" : trip.transporter || "";
                        html += `
                            <tr class="${tIndex % 2 === 0 ? 'bg-white' : 'bg-gray-50'}">
                                <td class="border p-2 text-center">${tIndex + 1}</td>
                                <td class="border p-2">${trip.trip_no}</td>
                                <td class="border p-2">${trip.date}</td>
                                <td class="border p-2">${trip.net_wt.toFixed(3)}</td>
                                <td class="border p-2">${trip.vehicle_type}</td>
                                <td class="border p-2">${transporterOrHarvester}</td>
                            </tr>
                        `;
                    });

                    html += `
                                        </tbody>
                                    </table>
                                    <p class="mt-2 font-semibold text-right text-sm text-gray-700">
                                        एकूण ट्रिप्स: ${plot.total_trips} | एकूण टनेज: ${plot.total.toFixed(3)}
                                    </p>
                                </div>
                            </details>
                        </div>
                    `;
                });

                html += `</div></div>`;
            });

            document.getElementById("responseSection").innerHTML = html;

            // ✅ accordion toggle function
            window.toggleAccordion = function (id, iconId) {
                const section = document.getElementById(id);
                const icon = document.getElementById(iconId);
                if (section.classList.contains("hidden")) {
                    section.classList.remove("hidden");
                    icon.style.transform = "rotate(180deg)"; // ▼ to ▲
                } else {
                    section.classList.add("hidden");
                    icon.style.transform = "rotate(0deg)"; // ▲ to ▼
                }
            };
        }














        else if (resp.type === "bills") {
          const groupedBills = {};
          resp.data.forEach(bill => {
            if (!groupedBills[bill.season]) groupedBills[bill.season] = [];
            groupedBills[bill.season].push(bill);
          });

          let html = `<h2 class="text-xl font-semibold text-green-700">🧾 ऊस बील माहिती (हंगामनुसार):</h2>`;
          for (const season in groupedBills) {
            html += `<div class="mt-4">
              <h3 class="text-lg font-bold text-indigo-700 mb-2">हंगाम: ${season}</h3>
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">`;
            groupedBills[season].forEach(bill => {
              html += `<div class="bg-white border border-gray-300 p-4 rounded-xl shadow">
                <h4 class="text-md font-bold text-indigo-600 mb-2">बिल क्र. ${bill.bill_name}</h4>
                <p><strong>कालावधी:</strong> ${bill.start_date} ते ${bill.end_date}</p>
                <p><strong>टनेज:</strong> ${bill.tonnage} टन</p>
                <p><strong>इरिगेशन टनेज कपात:</strong> ${bill.irr_tonnage} टन</p>
                <p><strong>रेट:</strong> ₹${bill.rate} / टन</p>
                <p><strong>एकूण:</strong> ₹${bill.gross}</p>
                <p><strong>कपात:</strong> ₹${bill.deduction}</p>
                <p><strong>नेट रक्कम:</strong> <span class="font-semibold text-green-600">₹${bill.net}</span></p>
                <p><strong>बँक:</strong> ${bill.bank}</p>
              </div>`;
            });
            html += `</div></div>`;
          }
          section.innerHTML = html;
        }

        else if (resp.type === "registrations") {
          const grouped = resp.data;  // ✅ Now already grouped by readable season like "2023-24"
        
          let html = `<h2 class="text-xl font-semibold text-green-700">📋 ऊस नोंदणी माहिती (हंगामनुसार)</h2>`;
        
          Object.keys(grouped).sort((a, b) => b.localeCompare(a)).forEach(season => {
            html += `<div class="mt-6">
              <h3 class="text-lg font-bold text-indigo-700 mb-2">🗓️ हंगाम: ${season}</h3>
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">`;
        
            grouped[season].forEach((record, index) => {
              html += `<div class="bg-white p-5 rounded-xl shadow-md border">
                <h3 class="text-lg font-semibold text-green-700 mb-2">नोंद #${index + 1}</h3>
                <p>🆔 <strong>नोंदणी क्र.:</strong> ${record.reg_no}</p>
                <p>📅 <strong>नोंदणी दिनांक:</strong> ${record.lagan_date}</p>
                <p>📍 <strong>सर्वे नं:</strong> ${record.survey_no}</p>
                <p>🌾 <strong>क्षेत्र:</strong> ${record.area} एकर</p>
                <p>🌱 <strong>ऊस हंगाम:</strong> ${record.cane_type}</p>
                <p>🏡 <strong>ऊस वाण:</strong> ${record.category}</p>
                <p>💧 <strong>मार्ग:</strong> ${record.route}</p>
                <!-- <p>📆 <strong>अपेक्षित तोडणी:</strong> ${record.harvest_date}</p> -->
                <p>🛢️ <strong>अपेक्षित उत्पादन:</strong> ${record.expected} टन</p>
                <p>⚙️ <strong>प्रत्यक्ष उत्पादन:</strong> ${record.actual} टन</p>`;
              if (record.photo) {
                html += `<img src="${record.photo}" class="clickable-photo mt-4 w-full h-48 rounded-lg object-cover border-2 border-green-600">`;
              } else {
                html += `<p class="text-sm text-gray-400 mt-3">📷 फोटो उपलब्ध नाही</p>`;
              }
              html += `</div>`;
            });
        
            html += `</div></div>`;
          });
        
          section.innerHTML = html;
        }
        



        else if (resp.type === "compost") {

          const compost = resp.data || {};

          if (Object.keys(compost).length === 0) {
              section.innerHTML = `
                <div class="bg-yellow-100 border border-yellow-300 p-4 rounded-lg shadow">
                  📭 कंपोस्ट विक्री माहिती उपलब्ध नाही.
                </div>`;
              return;
          }

          let html = `<h3 class="text-xl font-bold text-green-700 flex items-center mb-4">
              🧪 <span class="ml-2">कंपोस्ट विक्री माहिती</span>
          </h3>
          <div id="accordion" class="space-y-3">`;

          Object.keys(compost).sort((a,b)=>b-a).forEach(year => {

            const entries = compost[year] || [];

            html += `
            <div class="bg-white rounded-lg shadow">
              <button onclick="toggleAccordion('compost-${year}', 'icon-compost-${year}')"
              class="w-full flex items-center justify-between p-4 text-gray-800 font-semibold">

                📅 विक्री वर्ष: ${year}

                <svg id="icon-compost-${year}"
                class="w-5 h-5 transition-transform duration-200"
                width="20" height="20"
                fill="none" stroke="currentColor" stroke-width="2"
                viewBox="0 0 24 24">

                <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"/>

                </svg>

              </button>

              <div id="compost-${year}" class="hidden p-4 bg-green-50 rounded-b-lg">
              <div class="grid md:grid-cols-2 gap-4">`;

            entries.forEach((entry,index)=>{

              html += `
              <div class="bg-white border-l-4 border-green-600 p-3 rounded shadow-md space-y-1 text-sm text-gray-800">

                🆔 <strong>खेप नं:</strong> ${index+1}<br>
                🔢 <strong>पावती क्रमांक:</strong> ${entry.ISSUE_NO || ""}<br>
                📅 <strong>दिनांक:</strong> ${entry.ISSUE_DATE || ""}<br>
                ⚖️ <strong>वजन:</strong> ${entry.NET_WT || ""}<br>
                💰 <strong>रक्कम:</strong> ₹${entry.TAX_AMT || ""}

              </div>`;

            });

            html += `</div></div></div>`;

          });

          html += `</div>`;
          section.innerHTML = html;
        }


       
        else if (resp.type === "leave_balance") {
          renderLeaveBalance(resp);

        const data = resp.data;

        let html = `
        <h2 class="text-xl font-bold text-green-700 mb-4">
        📊 रजा शिल्लक
        </h2>
        `;

        Object.keys(data)
        .sort((a,b)=>b-a)
        .forEach(year=>{

        html += `

        <div class="mb-4 border rounded shadow">

        <div onclick="toggleLeaveYear('${year}')"
        class="bg-green-100 hover:bg-green-200 px-4 py-3 font-semibold flex justify-between items-center cursor-pointer">

        <span>📅 वर्ष: ${year}</span>

        <span id="leave-year-icon-${year}" class="transition-transform">
        ▼
        </span>

        </div>

        <div id="leave-year-${year}" class="hidden p-3">

        <table class="w-full table-auto text-sm bg-white">

        <thead class="bg-green-100 text-center">

        <tr>
        <th class="px-3 py-2">रजेचा प्रकार</th>
        <th class="px-3 py-2">Opening</th>
        <th class="px-3 py-2">घेतलेली</th>
        <th class="px-3 py-2">शिल्लक</th>
        </tr>

        </thead>

        <tbody>
        `;

        data[year].forEach(row=>{

        html+=`
        <tr class="border-t text-center">

        <td class="px-3 py-2 font-medium">
        ${row.type}
        </td>

        <td class="px-3 py-2">
        ${row.opening}
        </td>

        <td class="px-3 py-2 text-red-600">
        ${row.taken}
        </td>

        <td class="px-3 py-2 font-bold text-green-700">
        ${row.balance}
        </td>

        </tr>
        `;

        });

        html+=`
        </tbody>
        </table>

        </div>
        </div>
        `;

        });

        document.getElementById("responseSection").innerHTML = html;

        }
        

        else if (resp.type === "salary_slip") {
          renderSalary(resp);
        }
        
      
        

        else if (resp.type === "ai") {
          section.innerHTML = `<div class="bg-blue-100 border border-blue-300 p-4 rounded-lg shadow">🧠 उत्तर: ${resp.message}</div>`;
        }

        else if (resp.type === "error") {
          section.innerHTML = `<div class="bg-red-100 border border-red-300 p-4 rounded-lg shadow">${resp.message}</div>`;
        }

        else {
          section.innerHTML = `<div class="bg-yellow-100 border border-yellow-300 p-4 rounded-lg shadow">❓ प्रश्न समजला नाही. कृपया पुन्हा विचार करा.</div>`;
        }

        // ✅ Show back/logout buttons after query response
        document.getElementById("backBtn").classList.remove("hidden");
      })
      .catch(error => {
        console.error("Error:", error);
        section.innerHTML = `<div class="bg-red-100 border border-red-300 p-4 rounded-lg shadow">⚠️ काहीतरी चूक झाली आहे. कृपया नंतर प्रयत्न करा.</div>`;
      });
  };
});

function resetToHome() {
  const section = document.getElementById("responseSection");
  section.innerHTML = "";

  const backBtn = document.getElementById("backBtn");
  if (backBtn) {
    backBtn.classList.add("hidden"); // 🔹 Home hide करून फक्त Logout दिसेल
  }
}


let leaveBalanceData = null; // डेटा साठवण्यासाठी वैश्विक व्हेरिएबल
let isDataVisible = false; // डेटा दिसतोय की नाही हे ट्रॅक करा
let isFirstClick = true; // पहिला क्लिक ट्रॅक करा
let leaveHistoryData = null;
let isHistoryVisible = false;
let isHistoryFirstClick = true;
let salarySlipData = null;
let isSalaryVisible = false;
let isSalaryFirstClick = true;
let isPunchFirstClick = true;
let isPunchVisible = false;
let punchingInfoData = null;

function fetchInfo(query) {
  const section = document.getElementById("responseSection");
  const csrf_token = document.querySelector('[name=csrfmiddlewaretoken]').value;

  // टॉगल लॉजिक (existing code remains same)
  if (!isFirstClick && leaveBalanceData && query === "leave_balance") {
      isDataVisible = !isDataVisible;
      section.style.display = isDataVisible ? "block" : "none";
      if (isDataVisible) renderLeaveBalance({ data: leaveBalanceData });
      else section.innerHTML = "";
      return;
  }
  if (!isHistoryFirstClick && leaveHistoryData && query === "leave_history") {
      isHistoryVisible = !isHistoryVisible;
      section.style.display = isHistoryVisible ? "block" : "none";
      if (isHistoryVisible) renderLeaveHistory({ data: leaveHistoryData });
      else section.innerHTML = "";
      return;
  }
  if (!isSalaryFirstClick && salarySlipData && query === "salary_slip") {
      isSalaryVisible = !isSalaryVisible;
      section.style.display = isSalaryVisible ? "block" : "none";
      if (isSalaryVisible) renderSalary({ data: salarySlipData });
      else section.innerHTML = "";
      return;
  }
  if (!isPunchFirstClick && punchingInfoData && query === "punching_info") {
    isPunchVisible = !isPunchVisible;
    section.style.display = isPunchVisible ? "block" : "none";
    if (isPunchVisible) renderPunchingInfo({ data: punchingInfoData });
    else section.innerHTML = "";
    return;
}

  // पहिल्या क्लिकसाठी डेटा फेच
  section.innerHTML = '<div class="bg-gray-200 p-4 rounded">⏳ माहिती लोड करत आहे...</div>';
  section.style.display = "block";

  fetch("/ask/", {
      method: "POST",
      headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrf_token
      },
      body: JSON.stringify({ query })
  })
  .then(response => {
      if (!response.ok) {
          throw new Error(`HTTP error! Status: ${response.status}`);
      }
      return response.json();
  })
  .then(data => {
      console.log("📦 Full response from fetchInfo:", data);
      const resp = data.response;

      if (resp && resp.type === "leave_balance") {
          leaveBalanceData = resp.data;
          isDataVisible = true;
          isFirstClick = false;
          renderLeaveBalance(resp);
      } else if (resp && resp.type === "leave_history") {
          leaveHistoryData = resp.data;
          isHistoryVisible = true;
          isHistoryFirstClick = false;
          renderLeaveHistory(resp);
      } else if (resp.type === "salary_slip") {
          salarySlipData = resp.data;
          isSalaryVisible = true;
          isSalaryFirstClick = false;
          renderSalary({ data: salarySlipData });
      } else if (resp.type === "punching_info") {
          punchingInfoData = resp.data;
          isPunchVisible = true;
          isPunchFirstClick = false;
          renderPunchingInfo(resp);

      } else if (resp && resp.type === "error") {
          section.innerHTML = `<div class="bg-red-100 border border-red-300 p-4 rounded">${resp.message}</div>`;
          isDataVisible = false;
          isFirstClick = false;
      } else {
          section.innerHTML = `<div class="bg-yellow-100 border border-yellow-300 p-4 rounded">❓ माहिती मिळाली नाही.</div>`;
          isDataVisible = false;
          isFirstClick = false;
      }

      document.getElementById("backBtn")?.classList.remove("hidden");
  })
  .catch(error => {
      console.error("❌ Error in fetchInfo():", error);
      section.innerHTML = `<div class="bg-red-100 border border-red-300 p-4 rounded">⚠️ कनेक्शन त्रुटी. कृपया नंतर प्रयत्न करा.</div>`;
      isDataVisible = false;
      isFirstClick = false;
  });
}

function renderLeaveBalance(resp){

const data = resp.data;
const year = resp.year;

let html = `
<h2 class="text-xl font-bold text-green-700 mb-4">
📊 रजा शिल्लक
</h2>

<div class="mb-4 font-semibold text-gray-700">
📅 वर्ष : ${year}
</div>

<table class="w-full table-auto text-sm bg-white shadow rounded">

<thead class="bg-green-100 text-center">
<tr>
<th class="px-3 py-2">रजेचा प्रकार</th>
<th class="px-3 py-2">Opening</th>
<th class="px-3 py-2">घेतलेली</th>
<th class="px-3 py-2">शिल्लक</th>
</tr>
</thead>

<tbody>
`;

data.forEach(row=>{

html+=`
<tr class="border-t text-center">

<td class="px-3 py-2 font-medium">
${row.type}
</td>

<td class="px-3 py-2">
${row.opening}
</td>

<td class="px-3 py-2 text-red-600">
${row.taken}
</td>

<td class="px-3 py-2 text-green-700 font-bold">
${row.balance}
</td>

</tr>
`;

});

html+=`
</tbody>
</table>
`;

document.getElementById("responseSection").innerHTML = html;

}


function renderLeaveHistory(resp){

const data = resp.data;
const summary = resp.summary || {approved:0,pending:0,total:0};

if(!data || data.length === 0){

document.getElementById("responseSection").innerHTML = `
<div class="bg-yellow-100 border border-yellow-300 p-4 rounded">
🕵️‍♂️ रजेचा इतिहास सापडला नाही.
</div>`;

return;

}

const monthMap = {};

data.forEach(row => {

const month = row.from.split("-")[1];

if(!monthMap[month]) monthMap[month] = [];

monthMap[month].push(row);

});


const monthNames = {
"01":"जानेवारी",
"02":"फेब्रुवारी",
"03":"मार्च",
"04":"एप्रिल",
"05":"मे",
"06":"जून",
"07":"जुलै",
"08":"ऑगस्ट",
"09":"सप्टेंबर",
"10":"ऑक्टोबर",
"11":"नोव्हेंबर",
"12":"डिसेंबर"
};

const financialOrder = [
"04","05","06","07","08","09","10","11","12","01","02","03"
];

let html = `

<div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">

<div class="bg-green-100 border border-green-300 rounded-lg p-4 text-center shadow">
<p class="text-sm text-gray-600">मंजूर रजा</p>
<p class="text-xl font-bold text-green-700">${summary.approved}</p>
</div>

<div class="bg-yellow-100 border border-yellow-300 rounded-lg p-4 text-center shadow">
<p class="text-sm text-gray-600">प्रलंबित रजा</p>
<p class="text-xl font-bold text-yellow-700">${summary.pending}</p>
</div>

<div class="bg-blue-100 border border-blue-300 rounded-lg p-4 text-center shadow">
<p class="text-sm text-gray-600">एकूण अर्ज</p>
<p class="text-xl font-bold text-blue-700">${summary.total}</p>
</div>

</div>

<h2 class="text-xl font-bold text-blue-700 mb-4">
📅 रजेचा इतिहास (महिन्यानुसार)
</h2>
`;

Object.keys(monthMap)
.sort((a,b)=>financialOrder.indexOf(a)-financialOrder.indexOf(b))
.reverse()
.forEach(month => {

html += `
<div class="mt-4 border rounded shadow">

<div onclick="toggleLeaveMonth('${month}')"
class="bg-blue-100 hover:bg-blue-200 px-4 py-3 font-semibold text-blue-800 cursor-pointer flex justify-between items-center rounded-lg shadow-sm transition">

<span>
📅 ${monthNames[month]}
<span class="text-sm text-gray-600">(${monthMap[month].length} अर्ज)</span>
</span>

<span id="leave-icon-${month}" 
class="transition-transform text-lg">
▼
</span>

</div>

<div id="leave-month-${month}" class="hidden">

<table class="w-full table-auto text-sm border-collapse">

<thead class="bg-gray-100">

<tr>

<th class="px-4 py-2 text-left">अर्ज क्र.</th>
<th class="px-4 py-2 text-left">रजेचा प्रकार</th>
<th class="px-4 py-2 text-center">पासून</th>
<th class="px-4 py-2 text-center">पर्यंत</th>
<th class="px-4 py-2 text-center">दिवस</th>
<th class="px-4 py-2 text-center">स्थिती</th>
<th class="px-4 py-2 text-center">कारण</th>

</tr>

</thead>

<tbody>
`;

monthMap[month].forEach(row => {

html += `
<tr class="border-t">

<td class="px-4 py-2 text-left">${row.trans_no}</td>

<td class="px-4 py-2 text-left">${row.leave_label}</td>

<td class="px-4 py-2 text-center">${row.from}</td>

<td class="px-4 py-2 text-center">${row.to}</td>

<td class="px-4 py-2 text-center">${row.days}</td>

<td class="px-4 py-2 text-center">
${row.sanctioned==="Y"?"✅ मंजूर":"⏳ प्रलंबित"}
</td>

<td class="px-4 py-2 text-center">${row.reason}</td>

</tr>
`;

});

html += `
</tbody>
</table>
</div>
</div>
`;

});

document.getElementById("responseSection").innerHTML = html;

}

function renderSalary(resp) {
  const data = resp.data;
  let html = `<h2 class="text-2xl font-bold text-indigo-700 mb-4 flex items-center">💰 <span class="ml-2">पगार माहिती (महिनेनुसार)</span></h2>`;

  const monthMap = {
      1: "जानेवारी", 2: "फेब्रुवारी", 3: "मार्च", 4: "एप्रिल", 5: "मे", 6: "जून",
      7: "जुलै", 8: "ऑगस्ट", 9: "सप्टेंबर", 10: "ऑक्टोबर", 11: "नोव्हेंबर", 12: "डिसेंबर"
  };

  if (!data || data.length === 0) {
      html += `<div class="bg-yellow-100 border border-yellow-300 p-4 rounded">❌ पगार माहिती उपलब्ध नाही.</div>`;
  } else {
      data.forEach((r) => {
          console.log("Rendering month:", r.month, "Deductions:", r.deductions);
          html += `
            <div class="bg-white border-l-4 border-green-600 shadow-xl rounded-xl p-5 mb-6">
              <button class="w-full text-left text-lg font-bold text-green-700 mb-2 flex items-center justify-between" onclick="toggleMonth(this, ${r.month})">
                <span>📅 महिना: ${monthMap[r.month]} (${r.pay_date})</span>
                <span class="transform transition-transform duration-300">
                  <svg class="w-5 h-5" width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                  </svg>
                </span>
              </button>
              <div id="month-content-${r.month}" class="hidden mt-2">
                
                <div class="grid md:grid-cols-2 gap-4 text-sm text-gray-800">
                  <div>
                    <h4 class="font-semibold text-green-600 mb-1">👨‍💼 मिळकती (एकूण):</h4>
                    <ul class="list-disc ml-5">
                      <li>मूलभूत वेतन: ₹${r.basic.toLocaleString("hi-IN")}</li>
                      <li>DA: ₹${r.da.toLocaleString("hi-IN")}</li>
                      <li>फिक्स भत्ता: ₹${r.hra.toLocaleString("hi-IN")}</li>
                      <li>स्पेशल पे: ₹${r.special.toLocaleString("hi-IN")}</li>
                    </ul>
                  </div>
                  <div>
                    <h4 class="font-semibold text-red-600 mb-1">💸 कपात (एकूण):</h4>
                    <ul class="list-disc ml-5">`;
          if (r.deductions && r.deductions.length > 0) {
              r.deductions.forEach((d) => {
                  html += `<li>${d.label}: ₹${d.amount.toLocaleString("hi-IN")}</li>`;
              });
          } else {
              html += `<li>कपातीची माहिती उपलब्ध नाही</li>`;
          }
          html += `</ul></div></div>
                <div class="mt-4 text-sm text-gray-700">
                  🧾 <strong>एकूण रक्कम:</strong> ₹${r.total.toLocaleString("hi-IN")} |
                  <strong>नेट पेमेंट:</strong> ₹${r.net.toLocaleString("hi-IN")}<br>
                  🏦 <strong>बँक:</strong> ${r.bank} |
                  <strong>वाउचर:</strong> ${r.voucher}
                </div>
              </div>
            </div>`;
      });
  }

  document.getElementById("responseSection").innerHTML = html;
}

function renderPunchingInfo(resp) {

  const section = document.getElementById("responseSection");
  console.log("📦 Punching Response:", resp);

  if (!resp.data || resp.data.length === 0) {
    section.innerHTML = `
      <div class="bg-yellow-100 border border-yellow-300 p-4 rounded">
        ❓ पंचिंग माहिती उपलब्ध नाही.
      </div>`;
    return;
  }

  const monthNames = [
    "जानेवारी","फेब्रुवारी","मार्च","एप्रिल","मे","जून",
    "जुलै","ऑगस्ट","सप्टेंबर","ऑक्टोबर","नोव्हेंबर","डिसेंबर"
  ];

  const weekdays = ["रवि","सोम","मंगळ","बुध","गुरु","शुक्र","शनि"];

  let html = `
  <h2 class="text-2xl font-bold text-indigo-700 mb-2">
  📅 महिन्यानुसार पंचिंग माहिती
  </h2>

  <div class="flex flex-wrap gap-3 text-xs mb-4">

    <span class="px-2 py-1 bg-green-100 border rounded">
    P - उपस्थित
    </span>

    <span class="px-2 py-1 bg-yellow-100 border rounded">
    L / CL / SL - रजा
    </span>

    <span class="px-2 py-1 bg-red-100 border rounded">
    A / W / H - अनुपस्थित / सुट्टी
    </span>

  </div>
  `;

  resp.data.forEach(monthBlock => {

    const monthIndex = parseInt(monthBlock.month) - 1;
    const monthLabel = monthNames[monthIndex] || `महिना ${monthBlock.month}`;

    const daysMap = {};

    const year = new Date().getFullYear();

    const firstDay = new Date(year, monthIndex, 1).getDay();
    const totalDays = new Date(year, monthIndex + 1, 0).getDate();

    // ---------------------
    // Muster Data
    // ---------------------

    monthBlock.days.forEach(day => {

      daysMap[day.day] = {
        in_time: day.in_time || "--",
        out_time: day.out_time || "--",
        status: day.status || "--"
      };

    });


    // ---------------------
    // Punch Data
    // ---------------------

    if (monthBlock.punches) {

      monthBlock.punches.forEach(punch => {

        const day = parseInt(punch.date.split("-")[0], 10);

        const punchTime =
          punch.time.includes(":")
          ? punch.time
          : `${punch.time.substr(0,2)}:${punch.time.substr(2,2)}`;

        if (!daysMap[day]) {

          daysMap[day] = {
            in_time: punchTime,
            out_time: punchTime,
            status: "--"
          };

        }
        else {

          const currIn = daysMap[day].in_time;
          const currOut = daysMap[day].out_time;

          if (!currIn || currIn === "--" || punchTime < currIn) {
            daysMap[day].in_time = punchTime;
          }

          if (!currOut || currOut === "--" || punchTime > currOut) {
            daysMap[day].out_time = punchTime;
          }

        }

      });

    }


    // ---------------------
    // Month Card
    // ---------------------

    html += `
    <div class="mt-6 border border-indigo-200 rounded-lg shadow-sm overflow-hidden">

      <button
      class="w-full bg-indigo-100 text-indigo-800 px-4 py-2 flex justify-between items-center"
      onclick="toggleMonth(this, ${monthBlock.month})">

        <span>📆 ${monthLabel}</span>

        <svg
        class="w-5 h-5 transform transition-transform"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24">

        <path stroke-linecap="round" stroke-linejoin="round"
        stroke-width="2"
        d="M19 9l-7 7-7-7" />

        </svg>

      </button>


      <div id="month-content-${monthBlock.month}" class="hidden p-4">

      <div class="grid grid-cols-7 text-center font-semibold text-gray-700 bg-gray-100 rounded mb-2">
    `;


    // Weekdays Header

    weekdays.forEach(day => {

      html += `<div class="py-2 border-b text-xs">${day}</div>`;

    });


    html += `</div>
    <div class="grid grid-cols-7 gap-2 text-xs md:text-sm">
    `;


    // Empty slots

    for (let i = 0; i < firstDay; i++) {

      html += `<div></div>`;

    }


    // Days Loop

    for (let d = 1; d <= totalDays; d++) {

      const dayData =
        daysMap[d] || { in_time:"--", out_time:"--", status:"--" };

      const status = (dayData.status || "--").toUpperCase().trim();

      let bg = "bg-gray-100 border";
      let text = "text-gray-700";


      if (["CL","SL","PL","L"].includes(status)) {

        bg = "bg-yellow-100 border-yellow-400";

      }

      else if (status === "P") {

        bg = "bg-green-100 border-green-400";

      }

      else if (["A","W","H"].includes(status)) {

        bg = "bg-red-100 border-red-400";

      }


      html += `
      <div class="rounded-lg ${bg} p-2 h-20 flex flex-col items-center justify-center text-center ${text}">

        <div class="font-semibold text-sm">${d}</div>

        <div class="text-[11px]">IN ${dayData.in_time}</div>

        <div class="text-[11px]">OUT ${dayData.out_time}</div>

        <div class="text-[11px]">${status}</div>

      </div>
      `;

    }


    html += `</div>`;


    // Summary

    const s = monthBlock.summary;

    html += `
      <div class="mt-4 bg-white border border-green-200 rounded-xl p-4 shadow">

        <h3 class="text-lg font-semibold text-green-700 mb-2">
        📊 सारांश
        </h3>

        <ul class="grid grid-cols-2 md:grid-cols-3 gap-2 text-sm text-gray-800">

          <li>✅ उपस्थित: ${s.present || 0}</li>

          <li>❌ अनुपस्थित: ${s.absent || 0}</li>

          <li>🏖️ रजा: ${s.leave || 0}</li>

          <li>📅 साप्ताहिक सुट्टी: ${s.weekly_off || 0}</li>

          <li>🎉 सुट्ट्या: ${s.holidays || 0}</li>

          <li>⏰ उशिरा: ${s.late_count || 0}</li>

        </ul>

      </div>

      </div>
    </div>
    `;

  });


  section.innerHTML = html;

}



function renderMonthCalendar(monthData, monthName) {
  const year = 1970; // कॅलेंडर गणनेसाठी
  const monthIdx = monthNames.indexOf(monthName);
  const totalDays = new Date(year, monthIdx + 1, 0).getDate();
  const firstDay = new Date(year, monthIdx, 1).getDay();
  const weekdays = ["रवि", "सोम", "मंगळ", "बुध", "गुरु", "शुक्र", "शनि"];
  
  // दिवस मॅप तयार करा
  const daysMap = {};
  monthData.days.forEach(day => {
    daysMap[day.day] = {
      in_time: day.in_time || "--",
      out_time: day.out_time || "--",
      status: day.status || "--"
    };
  });

  let html = `
    <h3 class="text-xl font-bold text-indigo-700 mb-4">${monthName}</h3>
    <div class="grid grid-cols-7 text-center font-semibold text-gray-600 mb-2">
  `;
  
  // आठवड्याचे दिवस
  weekdays.forEach(day => html += `<div class="py-1 border-b">${day}</div>`);
  html += `</div><div class="grid grid-cols-7 gap-1 text-sm">`;
  
  // रिक्त जागा
  for (let i = 0; i < firstDay; i++) html += `<div class="p-4"></div>`;
  
  // दिवस रेंडर करा
  for (let d = 1; d <= totalDays; d++) {
    const dayData = daysMap[d] || { in_time: "--", out_time: "--", status: "--" };
  
    // Raw status ठेवून color logic साठी simplified code वापरू
    const rawStatus = (dayData.status || "--").toUpperCase().trim();
  
    let bg = "bg-gray-100", text = "text-gray-700";
  
    // ✅ Color logic
    if (["CL", "SL", "PL", "L"].includes(rawStatus)) {
      bg = "bg-yellow-100 border border-yellow-400";
      text = "text-yellow-700";
    } else if (rawStatus === "P" || rawStatus === "P*") {
      bg = "bg-green-100 border border-green-400";
      text = "text-green-700";
    } else if (rawStatus === "A") {
      bg = "bg-red-100 border border-red-400";
      text = "text-red-700";
    } else if (["H", "W"].includes(rawStatus)) {
      bg = "bg-blue-100 border border-blue-400";
      text = "text-blue-700";
    }
  
    html += `
      <div class="rounded-lg p-2 min-h-[80px] flex flex-col items-center justify-start text-center ${bg} ${text}">
        <div class="font-bold text-base">${d}</div>
        <div class="text-xs">IN: ${dayData.in_time}</div>
        <div class="text-xs">OUT: ${dayData.out_time}</div>
        <div class="text-xs">${dayData.status}</div>
      </div>`;
  }
  

  
  html += `</div>`;
  
  // पंचिंग इतिहास
  if (monthData.punches.length > 0) {
    html += `
      <div class="mt-6 bg-white border border-indigo-300 rounded-xl p-4 shadow">
        <h3 class="text-lg font-semibold text-indigo-700 mb-2">⏰ पंचिंग इतिहास</h3>
        <ul class="list-disc pl-5 text-sm text-gray-800">
    `;
    monthData.punches.forEach(p => {
      html += `<li>${p.date} - ${p.time} (${p.remark})</li>`;
    });
    html += `</ul></div>`;
  }
  
  // सारांश
  html += `
    <div class="mt-6 bg-white border border-green-300 rounded-xl p-4 shadow">
      <h3 class="text-lg font-semibold text-green-700 mb-2">📊 सारांश</h3>
      <ul class="grid grid-cols-2 md:grid-cols-3 gap-2 text-sm text-gray-800">
        <li>✅ उपस्थित: ${monthData.summary.present || 0}</li>
        <li>❌ अनुपस्थित: ${monthData.summary.absent || 0}</li>
        <li>🏖️ रजा: ${monthData.summary.leave || 0}</li>
        <li>📅 साप्ताहिक सुट्टी: ${monthData.summary.weekly_off || 0}</li>
        <li>🎉 सुट्ट्या: ${monthData.summary.holidays || 0}</li>
        <li>⏰ उशिरा: ${monthData.summary.late_count || 0}</li>
      </ul>
    </div>
  `;
  
  return html;
}

// Toggle function remains the same
function toggleMonth(button, month) {

  const content = document.getElementById(`month-content-${month}`);
  const icon = button.querySelector("svg");

  if (!content) return;

  if (content.classList.contains("hidden")) {
      content.classList.remove("hidden");
      icon.style.transform = "rotate(180deg)";
  } else {
      content.classList.add("hidden");
      icon.style.transform = "rotate(0deg)";
  }
}


// 🖼️ Modal logic with close button
document.addEventListener("click", function (e) {
  const modal = document.getElementById("imageModal");
  const modalImage = document.getElementById("modalImage");

  if (e.target.classList.contains("clickable-photo")) {
    modalImage.src = e.target.src;
    modal.classList.remove("hidden");
  }

  if (e.target.id === "imageModal" || e.target.id === "closeModal") {
    modal.classList.add("hidden");
  }
});

function toggleLeaveMonth(month){

const section = document.getElementById(`leave-month-${month}`);
const icon = document.getElementById(`leave-icon-${month}`);

if(section.classList.contains("hidden")){

section.classList.remove("hidden");
icon.style.transform="rotate(180deg)";

}
else{

section.classList.add("hidden");
icon.style.transform="rotate(0deg)";

}

}


function toggleLeaveYear(year){

const section = document.getElementById(`leave-year-${year}`);
const icon = document.getElementById(`leave-year-icon-${year}`);

if(section.classList.contains("hidden")){

section.classList.remove("hidden");
icon.style.transform="rotate(180deg)";

}else{

section.classList.add("hidden");
icon.style.transform="rotate(0deg)";

}

}