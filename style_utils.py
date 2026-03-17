import streamlit as st

def add_futuristic_ui():
    """
    Adds a high-end, futuristic UI with a 3D animated background and custom CSS.
    Optimized for Streamlit's scroll container.
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Rajdhani:wght@300;500;700&display=swap');

        :root {
            --neon-blue: #00f3ff;
            --neon-purple: #bc13fe;
            --deep-space: #020205;
            --glass-bg: rgba(10, 10, 20, 0.7);
        }

        /* Global Overrides */
        .stApp {
            background: #020205 !important;
            color: #e0e0e0;
            font-family: 'Rajdhani', sans-serif;
        }

        /* Futuristic Sidebar */
        section[data-testid="stSidebar"] {
            background: rgba(5, 5, 10, 0.95) !important;
            border-right: 1px solid var(--neon-blue);
            box-shadow: 5px 0 20px rgba(0, 243, 255, 0.1);
        }

        /* Glass Cards */
        div[data-testid="stVerticalBlock"] > div {
            background: var(--glass-bg);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(0, 243, 255, 0.1);
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.8);
            transition: transform 0.3s ease, border 0.3s ease;
        }

        /* Headers */
        h1, h2, h3 {
            font-family: 'Orbitron', sans-serif;
            text-transform: uppercase;
            letter-spacing: 2px;
            background: linear-gradient(to right, var(--neon-blue), var(--neon-purple));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            filter: drop-shadow(0 0 5px rgba(0, 243, 255, 0.5));
        }

        /* 3D Canvas Background */
        #bg-canvas {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            z-index: -1;
            pointer-events: none;
        }
        </style>

        <canvas id="bg-canvas"></canvas>

        <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
        <script>
        (function() {
            const canvas = document.getElementById('bg-canvas');
            if (!canvas) return;
            
            const scene = new THREE.Scene();
            const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
            const renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });
            renderer.setSize(window.innerWidth, window.innerHeight);

            // Particle System
            const particlesCount = 3000;
            const posArray = new Float32Array(particlesCount * 3);
            const mathPoints = new Float32Array(particlesCount * 3);

            for(let i=0; i < particlesCount * 3; i++) {
                posArray[i] = (Math.random() - 0.5) * 10;
                
                const t = i / 150;
                if (i % 3 === 0) {
                    mathPoints[i] = (2 + Math.cos(3*t)) * Math.cos(2*t);
                } else if (i % 3 === 1) {
                    mathPoints[i] = (2 + Math.cos(3*t)) * Math.sin(2*t);
                } else {
                    mathPoints[i] = Math.sin(3*t);
                }
            }

            const particlesGeometry = new THREE.BufferGeometry();
            particlesGeometry.setAttribute('position', new THREE.BufferAttribute(posArray, 3));

            const particlesMaterial = new THREE.PointsMaterial({
                size: 0.008,
                color: '#00f3ff',
                transparent: true,
                opacity: 0.8,
                blending: THREE.AdditiveBlending
            });

            const particlesMesh = new THREE.Points(particlesGeometry, particlesMaterial);
            scene.add(particlesMesh);

            camera.position.z = 3;

            // TRACK SCROLL ON STREAMLIT CONTAINER
            let scrollY = 0;
            const scroller = window.parent.document.querySelector('.main') || window;
            
            scroller.addEventListener('scroll', () => {
                if (scroller.scrollTop !== undefined) {
                    scrollY = scroller.scrollTop;
                } else {
                    scrollY = window.scrollY;
                }
            });

            function animate() {
                requestAnimationFrame(animate);
                
                particlesMesh.rotation.y += 0.001;
                particlesMesh.rotation.x = scrollY * 0.0005;

                const positions = particlesGeometry.attributes.position.array;
                const morphFactor = Math.min(scrollY / 800, 1);

                for(let i=0; i < particlesCount * 3; i++) {
                    const target = mathPoints[i] * 1.5;
                    const origin = posArray[i];
                    positions[i] = origin + (target - origin) * morphFactor;
                }
                particlesGeometry.attributes.position.needsUpdate = true;

                // Color based on scroll
                particlesMaterial.color.setHSL(0.5 + (morphFactor * 0.3), 1, 0.5);

                renderer.render(scene, camera);
            }

            window.addEventListener('resize', () => {
                camera.aspect = window.innerWidth / window.innerHeight;
                camera.updateProjectionMatrix();
                renderer.setSize(window.innerWidth, window.innerHeight);
            });

            animate();
        })();
        </script>
        """,
        unsafe_allow_html=True
    )

def landing_page_animation():
    """
    Shows a high-end 3D loader overlay. Uses a fresh key to force update.
    """
    if 'intro_3d_v2' not in st.session_state:
        st.markdown(
            """
            <div id="intro-overlay" style="position:fixed; top:0; left:0; width:100%; height:100%; background:#020205; z-index:9999; display:flex; flex-direction:column; justify-content:center; align-items:center; transition: opacity 1.5s ease;">
                <div class="loader-3d"></div>
                <h1 style="font-family:'Orbitron', sans-serif; font-size:4rem; color:#00f3ff; text-shadow:0 0 20px #00f3ff; margin-top:20px; letter-spacing:15px;">NIFTY PRO</h1>
                <p style="font-family:'Rajdhani', sans-serif; color:#bc13fe; letter-spacing:8px; text-transform:uppercase; font-weight:bold; animation: pulse 1.5s infinite;">CALIBRATING NEURAL LINK...</p>
            </div>
            <style>
                .loader-3d {
                    width: 120px;
                    height: 120px;
                    border: 1px solid rgba(0, 243, 255, 0.2);
                    border-top: 4px solid var(--neon-blue);
                    border-bottom: 4px solid var(--neon-purple);
                    border-radius: 50%;
                    animation: spin 0.8s cubic-bezier(0.68, -0.55, 0.27, 1.55) infinite;
                }
                @keyframes spin { 0% { transform: rotate(0deg) scale(1); } 50% { transform: rotate(180deg) scale(1.1); } 100% { transform: rotate(360deg) scale(1); } }
                @keyframes pulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.4; transform: scale(0.98); } }
            </style>
            <script>
                setTimeout(() => {
                    const overlay = document.getElementById('intro-overlay');
                    if (overlay) {
                        overlay.style.opacity = '0';
                        setTimeout(() => overlay.style.display = 'none', 1500);
                    }
                }, 3500);
            </script>
            """,
            unsafe_allow_html=True
        )
        st.session_state.intro_3d_v2 = True
