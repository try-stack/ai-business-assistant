"""
Enhanced Package Manager UI for the AI Customer Service Agent.
"""

import streamlit as st
import subprocess
import sys
import pkg_resources
from typing import List, Dict
import requests
try:
    from .styles import (
        load_custom_css, create_custom_header, create_metric_card,
        create_alert, create_loading_indicator, create_progress_bar
    )
except ImportError:
    from styles import (
        load_custom_css, create_custom_header, create_metric_card,
        create_alert, create_loading_indicator, create_progress_bar
    )

def get_installed_packages() -> List[Dict[str, str]]:
    """Get list of installed Python packages."""
    try:
        installed_packages = []
        for package in pkg_resources.working_set:
            installed_packages.append({
                "name": package.project_name,
                "version": package.version,
                "location": package.location
            })
        return sorted(installed_packages, key=lambda x: x["name"].lower())
    except Exception as e:
        st.error(f"Error getting installed packages: {e}")
        return []

def install_package(package_name: str) -> bool:
    """Install a Python package."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package_name],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except Exception:
        return False

def uninstall_package(package_name: str) -> bool:
    """Uninstall a Python package."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "uninstall", package_name, "-y"],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except Exception:
        return False

def upgrade_package(package_name: str) -> bool:
    """Upgrade a Python package."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", package_name],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except Exception:
        return False

def search_pypi(query: str) -> List[Dict]:
    """Search PyPI for packages."""
    try:
        # Using PyPI simple API (limited but functional)
        url = f"https://pypi.org/search/?q={query}"
        # For demo purposes, return some common AI/ML packages
        common_packages = [
            {"name": "numpy", "description": "Scientific computing library"},
            {"name": "pandas", "description": "Data manipulation and analysis"},
            {"name": "scikit-learn", "description": "Machine learning library"},
            {"name": "tensorflow", "description": "Deep learning framework"},
            {"name": "torch", "description": "PyTorch deep learning"},
            {"name": "matplotlib", "description": "Plotting library"},
            {"name": "seaborn", "description": "Statistical visualization"},
            {"name": "requests", "description": "HTTP library"},
            {"name": "beautifulsoup4", "description": "Web scraping"},
            {"name": "jupyter", "description": "Jupyter notebooks"},
        ]
        
        # Filter based on query
        if query:
            return [pkg for pkg in common_packages if query.lower() in pkg["name"].lower() or query.lower() in pkg["description"].lower()]
        return common_packages[:5]  # Return first 5 by default
    except Exception:
        return []

def package_manager_page():
    """Enhanced main package manager page."""
    
    # Load custom CSS
    load_custom_css()
    
    create_custom_header(
        "Python Package Manager",
        "Manage Python packages, dependencies, and project requirements",
        "🐍"
    )
    
    # Quick stats
    packages = get_installed_packages()
    total_packages = len(packages)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        create_metric_card("Installed Packages", str(total_packages), "📦")
    with col2:
        create_metric_card("Python Version", f"{sys.version_info.major}.{sys.version_info.minor}", "🐍")
    with col3:
        outdated_count = "N/A"  # Could implement outdated package check
        create_metric_card("Outdated", outdated_count, "⚠️")
    with col4:
        create_metric_card("Virtual Env", "Active" if hasattr(sys, 'real_prefix') or sys.base_prefix != sys.prefix else "None", "🔧")
    
    # Enhanced tabs for different functionalities
    tab1, tab2, tab3, tab4 = st.tabs([
        "📦 Installed Packages", 
        "🔍 Search & Install", 
        "⬆️ Upgrade Packages", 
        "📋 Requirements Manager"
    ])
    
    with tab1:
        st.header("Installed Packages")
        
        # Refresh button
        if st.button("🔄 Refresh Package List"):
            st.rerun()
        
        # Get installed packages
        packages = get_installed_packages()
        
        if packages:
            # Search filter
            search_filter = st.text_input("🔍 Filter packages:", placeholder="Type to filter...")
            
            if search_filter:
                packages = [pkg for pkg in packages if search_filter.lower() in pkg["name"].lower()]
            
            # Display packages in a nice table
            st.write(f"**Total packages:** {len(packages)}")
            
            for pkg in packages:
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                
                with col1:
                    st.write(f"**{pkg['name']}**")
                
                with col2:
                    st.write(f"v{pkg['version']}")
                
                with col3:
                    st.write("📍 Installed")
                
                with col4:
                    if st.button("🗑️", key=f"uninstall_{pkg['name']}", help=f"Uninstall {pkg['name']}"):
                        with st.spinner(f"Uninstalling {pkg['name']}..."):
                            if uninstall_package(pkg['name']):
                                st.success(f"✅ Successfully uninstalled {pkg['name']}")
                                st.rerun()
                            else:
                                st.error(f"❌ Failed to uninstall {pkg['name']}")
        else:
            st.info("No packages found.")
    
    with tab2:
        st.header("Search & Install Packages")
        
        # Search input
        search_query = st.text_input("🔍 Search PyPI:", placeholder="Enter package name...")
        
        if search_query:
            packages = search_pypi(search_query)
            
            if packages:
                st.write(f"**Found {len(packages)} packages:**")
                
                for pkg in packages:
                    col1, col2, col3 = st.columns([3, 4, 2])
                    
                    with col1:
                        st.write(f"**{pkg['name']}**")
                    
                    with col2:
                        st.write(pkg['description'])
                    
                    with col3:
                        if st.button("📥 Install", key=f"install_{pkg['name']}"):
                            with st.spinner(f"Installing {pkg['name']}..."):
                                if install_package(pkg['name']):
                                    st.success(f"✅ Successfully installed {pkg['name']}")
                                else:
                                    st.error(f"❌ Failed to install {pkg['name']}")
            else:
                st.info("No packages found for your search.")
        
        st.markdown("---")
        
        # Manual install
        st.subheader("Manual Installation")
        manual_package = st.text_input("📦 Package name:", placeholder="e.g., numpy==1.21.0")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📥 Install Package"):
                if manual_package:
                    with st.spinner(f"Installing {manual_package}..."):
                        if install_package(manual_package):
                            st.success(f"✅ Successfully installed {manual_package}")
                        else:
                            st.error(f"❌ Failed to install {manual_package}")
                else:
                    st.warning("Please enter a package name.")
        
        with col2:
            # Install from requirements.txt
            if st.button("📄 Install from requirements.txt"):
                try:
                    with open("requirements.txt", "r") as f:
                        requirements = f.read()
                    
                    with st.spinner("Installing packages from requirements.txt..."):
                        result = subprocess.run(
                            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                            capture_output=True,
                            text=True
                        )
                        
                        if result.returncode == 0:
                            st.success("✅ Successfully installed all requirements!")
                        else:
                            st.error("❌ Failed to install requirements")
                            st.error(result.stderr)
                            
                except FileNotFoundError:
                    st.error("❌ requirements.txt file not found")
                except Exception as e:
                    st.error(f"❌ Error: {e}")
    
    with tab3:
        st.header("Upgrade Packages")
        
        # Get installed packages for upgrade
        packages = get_installed_packages()
        
        if packages:
            # Upgrade all
            if st.button("⬆️ Upgrade All Packages"):
                with st.spinner("Upgrading all packages..."):
                    success_count = 0
                    for pkg in packages:
                        if upgrade_package(pkg['name']):
                            success_count += 1
                    
                    st.success(f"✅ Successfully upgraded {success_count}/{len(packages)} packages")
                    st.rerun()
            
            st.markdown("---")
            
            # Individual package upgrades
            st.subheader("Individual Package Upgrades")
            
            for pkg in packages[:10]:  # Show first 10 packages
                col1, col2, col3 = st.columns([3, 2, 2])
                
                with col1:
                    st.write(f"**{pkg['name']}**")
                
                with col2:
                    st.write(f"v{pkg['version']}")
                
                with col3:
                    if st.button("⬆️ Upgrade", key=f"upgrade_{pkg['name']}"):
                        with st.spinner(f"Upgrading {pkg['name']}..."):
                            if upgrade_package(pkg['name']):
                                st.success(f"✅ Successfully upgraded {pkg['name']}")
                                st.rerun()
                            else:
                                st.error(f"❌ Failed to upgrade {pkg['name']}")
    
    with tab4:
        st.header("Requirements Management")
        
        # Generate requirements.txt
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📄 Generate requirements.txt"):
                try:
                    result = subprocess.run(
                        [sys.executable, "-m", "pip", "freeze"],
                        capture_output=True,
                        text=True
                    )
                    
                    if result.returncode == 0:
                        with open("requirements.txt", "w") as f:
                            f.write(result.stdout)
                        
                        st.success("✅ requirements.txt generated successfully!")
                        st.download_button(
                            label="💾 Download requirements.txt",
                            data=result.stdout,
                            file_name="requirements.txt",
                            mime="text/plain"
                        )
                    else:
                        st.error("❌ Failed to generate requirements.txt")
                        
                except Exception as e:
                    st.error(f"❌ Error: {e}")
        
        with col2:
            # Upload requirements.txt
            uploaded_file = st.file_uploader("📤 Upload requirements.txt", type="txt")
            
            if uploaded_file is not None:
                requirements_content = str(uploaded_file.read(), "utf-8")
                
                st.text_area("Requirements content:", requirements_content, height=200)
                
                if st.button("📥 Install from uploaded file"):
                    try:
                        # Save uploaded content to temporary file
                        with open("temp_requirements.txt", "w") as f:
                            f.write(requirements_content)
                        
                        with st.spinner("Installing packages..."):
                            result = subprocess.run(
                                [sys.executable, "-m", "pip", "install", "-r", "temp_requirements.txt"],
                                capture_output=True,
                                text=True
                            )
                            
                            if result.returncode == 0:
                                st.success("✅ Successfully installed all packages!")
                            else:
                                st.error("❌ Failed to install packages")
                                st.error(result.stderr)
                                
                    except Exception as e:
                        st.error(f"❌ Error: {e}")
        
        # Show current requirements.txt if it exists
        try:
            with open("requirements.txt", "r") as f:
                current_requirements = f.read()
            
            st.subheader("Current requirements.txt")
            st.code(current_requirements, language="text")
            
        except FileNotFoundError:
            st.info("ℹ️ No requirements.txt file found in the current directory.")

if __name__ == "__main__":
    package_manager_page()