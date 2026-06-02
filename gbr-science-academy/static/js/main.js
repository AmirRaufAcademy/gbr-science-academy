/* G.B.R Science Academy - Scripts */

document.addEventListener('DOMContentLoaded', function() {
    
    // ==========================================
    // 1. Mobile Sidebar Navigation Drawer
    // ==========================================
    const menuToggle = document.getElementById('menuToggle');
    const mobileSidebar = document.getElementById('mobileSidebar');
    const sidebarClose = document.getElementById('sidebarClose');
    const sidebarOverlay = document.getElementById('sidebarOverlay');

    if (menuToggle && mobileSidebar && sidebarClose && sidebarOverlay) {
        menuToggle.addEventListener('click', () => {
            mobileSidebar.classList.add('open');
            sidebarOverlay.classList.add('show');
        });

        const closeSidebar = () => {
            mobileSidebar.classList.remove('open');
            sidebarOverlay.classList.remove('show');
        };

        sidebarClose.addEventListener('click', closeSidebar);
        sidebarOverlay.addEventListener('click', closeSidebar);
    }

    // ==========================================
    // 2. Fetch & Render Dynamic Notices Timeline
    // ==========================================
    const noticesContainer = document.getElementById('noticesTimeline');

    function fetchAndRenderNotices() {
        if (!noticesContainer) return;
        
        noticesContainer.innerHTML = `
            <div style="text-align: center; color: var(--text-muted); padding: 30px;">
                <i class="fa-solid fa-spinner fa-spin"></i> Syncing Notice Board...
            </div>
        `;

        fetch('/notices')
            .then(res => res.json())
            .then(data => {
                if (data.length === 0) {
                    noticesContainer.innerHTML = `
                        <div style="text-align: center; color: var(--text-muted); padding: 30px;">
                            <i class="fa-regular fa-folder-open"></i> Notice Board is empty.
                        </div>
                    `;
                    return;
                }

                let html = '';
                data.forEach(row => {
                    // Category icon
                    let icon = 'fa-bullhorn';
                    if (row.category === 'Achievement') icon = 'fa-trophy';
                    if (row.category === 'Event') icon = 'fa-calendar-days';

                    html += `
                        <div class="notice-box">
                            <div class="notice-meta">
                                <span class="notice-badge"><i class="fa-solid ${icon}"></i> ${row.category}</span>
                                <span><i class="fa-regular fa-calendar"></i> ${row.date}</span>
                            </div>
                            <h3>${row.title}</h3>
                            <p>${row.description}</p>
                        </div>
                    `;
                });
                noticesContainer.innerHTML = html;
            })
            .catch(err => {
                noticesContainer.innerHTML = `
                    <div style="text-align: center; color: #ef4444; padding: 30px;">
                        <i class="fa-solid fa-triangle-exclamation"></i> Notices load karne me error.
                    </div>
                `;
            });
    }

    // Trigger on load
    fetchAndRenderNotices();

    // ==========================================
    // 3. Quick WhatsApp Chat Integration
    // ==========================================
    const whatsappBtn = document.getElementById('whatsappBtn');
    if (whatsappBtn) {
        whatsappBtn.addEventListener('click', function() {
            const phone = "923006463651"; // Real WhatsApp phone number from Gujranwala campus
            const text = encodeURIComponent("Assalam-o-Alaikum G.B.R Science Academy! Mujhe admission ke hawaale se information chahiye.");
            const url = `https://wa.me/${phone}?text=${text}`;
            window.open(url, '_blank');
        });
    }
});
