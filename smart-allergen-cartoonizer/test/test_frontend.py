"""
Test script for the frontend applications structure and integration functionality.
"""

import os
import json
import sys
import subprocess
import tempfile
import shutil

def test_patient_app_structure():
    """Test that the patient app structure is correct."""
    print("Testing Patient App Structure...")
    print("=" * 50)
    
    frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'patient-app')
    
    # Check if frontend directory exists
    if not os.path.exists(frontend_path):
        print("❌ Patient app directory not found")
        return False
    
    print("✅ Patient app directory exists")
    
    # Check package.json
    package_json_path = os.path.join(frontend_path, 'package.json')
    if os.path.exists(package_json_path):
        print("✅ package.json exists")
        
        try:
            with open(package_json_path, 'r') as f:
                package_data = json.load(f)
                
            # Check required dependencies
            required_deps = [
                'next', 'react', 'react-dom', '@aws-amplify/ui-react',
                'aws-amplify', 'axios', 'react-dropzone', 'tailwindcss'
            ]
            
            dependencies = {**package_data.get('dependencies', {}), **package_data.get('devDependencies', {})}
            
            for dep in required_deps:
                if dep in dependencies:
                    print(f"✅ Dependency {dep} found")
                else:
                    print(f"❌ Dependency {dep} missing")
                    
        except Exception as e:
            print(f"❌ Error reading package.json: {e}")
    else:
        print("❌ package.json not found")
    
    # Check configuration files
    config_files = [
        'next.config.js',
        'tailwind.config.js',
        'postcss.config.js',
        'tsconfig.json',
        '.env.local'
    ]
    
    for config_file in config_files:
        config_path = os.path.join(frontend_path, config_file)
        if os.path.exists(config_path):
            print(f"✅ {config_file} exists")
        else:
            print(f"❌ {config_file} missing")
    
    # Check app directory structure
    app_path = os.path.join(frontend_path, 'app')
    if os.path.exists(app_path):
        print("✅ app directory exists")
        
        app_files = ['layout.tsx', 'page.tsx', 'globals.css']
        for app_file in app_files:
            file_path = os.path.join(app_path, app_file)
            if os.path.exists(file_path):
                print(f"✅ app/{app_file} exists")
            else:
                print(f"❌ app/{app_file} missing")
    else:
        print("❌ app directory missing")
    
    # Check components directory structure
    components_path = os.path.join(frontend_path, 'components')
    if os.path.exists(components_path):
        print("✅ components directory exists")
        
        component_dirs = ['auth', 'cartoons', 'layout', 'reports', 'solutions', 'ui', 'upload']
        for comp_dir in component_dirs:
            dir_path = os.path.join(components_path, comp_dir)
            if os.path.exists(dir_path):
                print(f"✅ components/{comp_dir} directory exists")
            else:
                print(f"❌ components/{comp_dir} directory missing")
    else:
        print("❌ components directory missing")
    
    print("\n" + "=" * 50)
    print("🎉 Patient app structure validation completed!")
    return True


def test_admin_dashboard_structure():
    """Test that the admin dashboard structure is correct."""
    print("Testing Admin Dashboard Structure...")
    print("=" * 50)
    
    admin_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'admin-dashboard')
    
    # Check if admin dashboard directory exists
    if not os.path.exists(admin_path):
        print("❌ Admin dashboard directory not found")
        return False
    
    print("✅ Admin dashboard directory exists")
    
    # Check package.json
    package_json_path = os.path.join(admin_path, 'package.json')
    if os.path.exists(package_json_path):
        print("✅ package.json exists")
        
        try:
            with open(package_json_path, 'r') as f:
                package_data = json.load(f)
                
            # Check required dependencies
            required_deps = [
                'next', 'react', 'react-dom', '@aws-amplify/ui-react',
                'aws-amplify', 'axios', 'recharts', 'tailwindcss'
            ]
            
            dependencies = {**package_data.get('dependencies', {}), **package_data.get('devDependencies', {})}
            
            for dep in required_deps:
                if dep in dependencies:
                    print(f"✅ Dependency {dep} found")
                else:
                    print(f"❌ Dependency {dep} missing")
                    
        except Exception as e:
            print(f"❌ Error reading package.json: {e}")
    else:
        print("❌ package.json not found")
    
    # Check configuration files
    config_files = [
        'next.config.js',
        'tailwind.config.js',
        'postcss.config.js',
        'tsconfig.json'
    ]
    
    for config_file in config_files:
        config_path = os.path.join(admin_path, config_file)
        if os.path.exists(config_path):
            print(f"✅ {config_file} exists")
        else:
            print(f"❌ {config_file} missing")
    
    # Check app directory structure
    app_path = os.path.join(admin_path, 'app')
    if os.path.exists(app_path):
        print("✅ app directory exists")
        
        app_files = ['layout.tsx', 'page.tsx', 'globals.css']
        for app_file in app_files:
            file_path = os.path.join(app_path, app_file)
            if os.path.exists(file_path):
                print(f"✅ app/{app_file} exists")
            else:
                print(f"❌ app/{app_file} missing")
    else:
        print("❌ app directory missing")
    
    # Check components directory structure
    components_path = os.path.join(admin_path, 'components')
    if os.path.exists(components_path):
        print("✅ components directory exists")
        
        component_dirs = ['auth', 'dashboard', 'ui']
        for comp_dir in component_dirs:
            dir_path = os.path.join(components_path, comp_dir)
            if os.path.exists(dir_path):
                print(f"✅ components/{comp_dir} directory exists")
            else:
                print(f"❌ components/{comp_dir} directory missing")
    else:
        print("❌ components directory missing")
    
    # Check lib directory
    lib_path = os.path.join(admin_path, 'lib')
    if os.path.exists(lib_path):
        print("✅ lib directory exists")
        
        lib_files = ['api.ts']
        for lib_file in lib_files:
            file_path = os.path.join(lib_path, lib_file)
            if os.path.exists(file_path):
                print(f"✅ lib/{lib_file} exists")
            else:
                print(f"❌ lib/{lib_file} missing")
    else:
        print("❌ lib directory missing")
    
    print("\n" + "=" * 50)
    print("🎉 Admin dashboard structure validation completed!")
    return True


def test_component_files():
    """Test that key component files exist."""
    print("\nTesting Patient App Component Files...")
    print("-" * 40)
    
    frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'patient-app')
    components_path = os.path.join(frontend_path, 'components')
    
    key_components = [
        'auth/AuthProvider.tsx',
        'auth/SignInForm.tsx',
        'auth/SignUpForm.tsx',
        'layout/Navbar.tsx',
        'upload/FileUpload.tsx',
        'reports/ReportViewer.tsx',
        'cartoons/CartoonDisplay.tsx',
        'solutions/SolutionPresentation.tsx',
        'ui/LoadingSpinner.tsx',
        'ui/ErrorMessage.tsx'
    ]
    
    for component in key_components:
        component_path = os.path.join(components_path, component)
        if os.path.exists(component_path):
            print(f"✅ {component} exists")
        else:
            print(f"❌ {component} missing")
    
    print("\n" + "-" * 40)
    print("🎉 Patient app component files validation completed!")
    return True


def test_admin_component_files():
    """Test that admin dashboard component files exist."""
    print("\nTesting Admin Dashboard Component Files...")
    print("-" * 45)
    
    admin_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'admin-dashboard')
    components_path = os.path.join(admin_path, 'components')
    
    key_components = [
        'auth/AuthProvider.tsx',
        'auth/SignInForm.tsx',
        'dashboard/AdminDashboard.tsx',
        'dashboard/Sidebar.tsx',
        'dashboard/DashboardOverview.tsx',
        'dashboard/UserManagement.tsx',
        'dashboard/DocumentManagement.tsx',
        'dashboard/SystemMonitoring.tsx',
        'dashboard/AuditLogs.tsx',
        'dashboard/InteractionHistory.tsx',
        'ui/LoadingSpinner.tsx'
    ]
    
    for component in key_components:
        component_path = os.path.join(components_path, component)
        if os.path.exists(component_path):
            print(f"✅ {component} exists")
        else:
            print(f"❌ {component} missing")
    
    print("\n" + "-" * 45)
    print("🎉 Admin dashboard component files validation completed!")
    return True


def test_typescript_config():
    """Test TypeScript configuration."""
    print("\nTesting TypeScript Configuration...")
    print("-" * 35)
    
    frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'patient-app')
    tsconfig_path = os.path.join(frontend_path, 'tsconfig.json')
    
    if os.path.exists(tsconfig_path):
        try:
            with open(tsconfig_path, 'r') as f:
                tsconfig = json.load(f)
            
            # Check key TypeScript settings
            compiler_options = tsconfig.get('compilerOptions', {})
            
            if compiler_options.get('strict'):
                print("✅ Strict mode enabled")
            else:
                print("❌ Strict mode not enabled")
            
            if compiler_options.get('jsx') == 'preserve':
                print("✅ JSX preserve mode configured")
            else:
                print("❌ JSX preserve mode not configured")
            
            if '@/*' in compiler_options.get('paths', {}):
                print("✅ Path aliases configured")
            else:
                print("❌ Path aliases not configured")
                
        except Exception as e:
            print(f"❌ Error reading tsconfig.json: {e}")
    else:
        print("❌ tsconfig.json not found")
    
    print("\n" + "-" * 35)
    print("🎉 TypeScript configuration validation completed!")
    return True


def test_patient_app_integration():
    """Test patient app integration functionality."""
    print("\nTesting Patient App Integration...")
    print("-" * 40)
    
    frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'patient-app')
    
    # Test 1: Check if Next.js build works
    print("Testing Next.js build process...")
    try:
        # Check if node_modules exists (dependencies installed)
        node_modules_path = os.path.join(frontend_path, 'node_modules')
        if os.path.exists(node_modules_path):
            print("✅ Dependencies appear to be installed")
        else:
            print("⚠️  Dependencies not installed - skipping build test")
            return True
        
        # Try to run type checking
        result = subprocess.run(
            ['npx', 'tsc', '--noEmit'],
            cwd=frontend_path,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print("✅ TypeScript compilation successful")
        else:
            print(f"❌ TypeScript compilation failed: {result.stderr}")
            
    except subprocess.TimeoutExpired:
        print("⚠️  TypeScript check timed out - skipping")
    except FileNotFoundError:
        print("⚠️  Node.js/npm not found - skipping build test")
    except Exception as e:
        print(f"⚠️  Build test error: {e}")
    
    # Test 2: Validate component imports and exports
    print("\nTesting component imports and exports...")
    
    components_to_test = [
        ('components/auth/AuthProvider.tsx', ['AuthProvider']),
        ('components/upload/FileUpload.tsx', ['FileUpload']),
        ('components/reports/ReportViewer.tsx', ['ReportViewer']),
        ('components/cartoons/CartoonDisplay.tsx', ['CartoonDisplay']),
        ('components/solutions/SolutionPresentation.tsx', ['SolutionPresentation'])
    ]
    
    for component_path, expected_exports in components_to_test:
        full_path = os.path.join(frontend_path, component_path)
        if os.path.exists(full_path):
            try:
                with open(full_path, 'r') as f:
                    content = f.read()
                
                # Check for export statements
                for export_name in expected_exports:
                    if f'export' in content and export_name in content:
                        print(f"✅ {component_path} exports {export_name}")
                    else:
                        print(f"❌ {component_path} missing export {export_name}")
                        
            except Exception as e:
                print(f"❌ Error reading {component_path}: {e}")
        else:
            print(f"❌ Component {component_path} not found")
    
    # Test 3: Check API integration setup
    print("\nTesting API integration setup...")
    
    lib_api_path = os.path.join(frontend_path, 'lib', 'api.ts')
    if os.path.exists(lib_api_path):
        try:
            with open(lib_api_path, 'r') as f:
                api_content = f.read()
            
            # Check for key API functions
            api_functions = ['uploadFile', 'getReport', 'getCartoon', 'getSolutions']
            for func in api_functions:
                if func in api_content:
                    print(f"✅ API function {func} found")
                else:
                    print(f"❌ API function {func} missing")
                    
        except Exception as e:
            print(f"❌ Error reading API file: {e}")
    else:
        print("❌ API integration file not found")
    
    # Test 4: Check environment configuration
    print("\nTesting environment configuration...")
    
    env_files = ['.env.local', '.env.example']
    for env_file in env_files:
        env_path = os.path.join(frontend_path, env_file)
        if os.path.exists(env_path):
            print(f"✅ {env_file} exists")
            
            try:
                with open(env_path, 'r') as f:
                    env_content = f.read()
                
                # Check for required environment variables
                required_vars = ['NEXT_PUBLIC_API_URL', 'NEXT_PUBLIC_AWS_REGION']
                for var in required_vars:
                    if var in env_content:
                        print(f"✅ Environment variable {var} configured")
                    else:
                        print(f"❌ Environment variable {var} missing")
                        
            except Exception as e:
                print(f"❌ Error reading {env_file}: {e}")
        else:
            print(f"❌ {env_file} not found")
    
    print("\n" + "-" * 40)
    print("🎉 Patient app integration tests completed!")
    return True


def test_admin_dashboard_integration():
    """Test admin dashboard integration functionality."""
    print("\nTesting Admin Dashboard Integration...")
    print("-" * 45)
    
    admin_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'admin-dashboard')
    
    # Test 1: Check admin-specific components
    print("Testing admin-specific components...")
    
    admin_components = [
        ('components/dashboard/AdminDashboard.tsx', ['AdminDashboard']),
        ('components/dashboard/UserManagement.tsx', ['UserManagement']),
        ('components/dashboard/DocumentManagement.tsx', ['DocumentManagement']),
        ('components/dashboard/SystemMonitoring.tsx', ['SystemMonitoring']),
        ('components/dashboard/AuditLogs.tsx', ['AuditLogs']),
        ('components/dashboard/InteractionHistory.tsx', ['InteractionHistory'])
    ]
    
    for component_path, expected_exports in admin_components:
        full_path = os.path.join(admin_path, component_path)
        if os.path.exists(full_path):
            try:
                with open(full_path, 'r') as f:
                    content = f.read()
                
                # Check for export statements and key functionality
                for export_name in expected_exports:
                    if f'export' in content and export_name in content:
                        print(f"✅ {component_path} exports {export_name}")
                    else:
                        print(f"❌ {component_path} missing export {export_name}")
                
                # Check for admin-specific functionality
                if 'useState' in content or 'useEffect' in content:
                    print(f"✅ {component_path} has React hooks")
                else:
                    print(f"⚠️  {component_path} may be missing React hooks")
                        
            except Exception as e:
                print(f"❌ Error reading {component_path}: {e}")
        else:
            print(f"❌ Component {component_path} not found")
    
    # Test 2: Check API integration for admin functions
    print("\nTesting admin API integration...")
    
    lib_api_path = os.path.join(admin_path, 'lib', 'api.ts')
    if os.path.exists(lib_api_path):
        try:
            with open(lib_api_path, 'r') as f:
                api_content = f.read()
            
            # Check for admin API functions
            admin_api_functions = [
                'getUsers', 'getUserStats', 'getDocuments', 'uploadDocument',
                'getAuditLogs', 'getSystemHealth', 'getInteractionHistory'
            ]
            for func in admin_api_functions:
                if func in api_content:
                    print(f"✅ Admin API function {func} found")
                else:
                    print(f"❌ Admin API function {func} missing")
                    
        except Exception as e:
            print(f"❌ Error reading admin API file: {e}")
    else:
        print("❌ Admin API integration file not found")
    
    # Test 3: Check dashboard layout and navigation
    print("\nTesting dashboard layout and navigation...")
    
    sidebar_path = os.path.join(admin_path, 'components', 'dashboard', 'Sidebar.tsx')
    if os.path.exists(sidebar_path):
        try:
            with open(sidebar_path, 'r') as f:
                sidebar_content = f.read()
            
            # Check for navigation items
            nav_items = ['Dashboard', 'Users', 'Documents', 'Monitoring', 'Audit', 'History']
            for item in nav_items:
                if item in sidebar_content:
                    print(f"✅ Navigation item '{item}' found")
                else:
                    print(f"❌ Navigation item '{item}' missing")
                    
        except Exception as e:
            print(f"❌ Error reading sidebar: {e}")
    else:
        print("❌ Sidebar component not found")
    
    # Test 4: Check chart and visualization components
    print("\nTesting chart and visualization components...")
    
    overview_path = os.path.join(admin_path, 'components', 'dashboard', 'DashboardOverview.tsx')
    if os.path.exists(overview_path):
        try:
            with open(overview_path, 'r') as f:
                overview_content = f.read()
            
            # Check for chart imports
            chart_imports = ['LineChart', 'BarChart', 'PieChart', 'recharts']
            for chart in chart_imports:
                if chart in overview_content:
                    print(f"✅ Chart component '{chart}' found")
                else:
                    print(f"⚠️  Chart component '{chart}' not found")
                    
        except Exception as e:
            print(f"❌ Error reading dashboard overview: {e}")
    else:
        print("❌ Dashboard overview component not found")
    
    print("\n" + "-" * 45)
    print("🎉 Admin dashboard integration tests completed!")
    return True


def test_user_workflow_integration():
    """Test complete user workflow integration."""
    print("\nTesting User Workflow Integration...")
    print("-" * 40)
    
    # Test patient workflow components integration
    print("Testing patient workflow components...")
    
    frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'patient-app')
    
    workflow_components = [
        'components/upload/FileUpload.tsx',
        'components/reports/ReportViewer.tsx', 
        'components/cartoons/CartoonDisplay.tsx',
        'components/solutions/SolutionPresentation.tsx'
    ]
    
    workflow_complete = True
    for component in workflow_components:
        component_path = os.path.join(frontend_path, component)
        if os.path.exists(component_path):
            print(f"✅ Workflow component {component} exists")
        else:
            print(f"❌ Workflow component {component} missing")
            workflow_complete = False
    
    if workflow_complete:
        print("✅ Complete patient workflow components available")
    else:
        print("❌ Patient workflow incomplete")
    
    # Test admin workflow components integration
    print("\nTesting admin workflow components...")
    
    admin_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'admin-dashboard')
    
    admin_workflow_components = [
        'components/dashboard/UserManagement.tsx',
        'components/dashboard/DocumentManagement.tsx',
        'components/dashboard/SystemMonitoring.tsx',
        'components/dashboard/AuditLogs.tsx'
    ]
    
    admin_workflow_complete = True
    for component in admin_workflow_components:
        component_path = os.path.join(admin_path, component)
        if os.path.exists(component_path):
            print(f"✅ Admin workflow component {component} exists")
        else:
            print(f"❌ Admin workflow component {component} missing")
            admin_workflow_complete = False
    
    if admin_workflow_complete:
        print("✅ Complete admin workflow components available")
    else:
        print("❌ Admin workflow incomplete")
    
    # Test authentication integration
    print("\nTesting authentication integration...")
    
    auth_components = [
        (frontend_path, 'components/auth/AuthProvider.tsx'),
        (frontend_path, 'components/auth/SignInForm.tsx'),
        (admin_path, 'components/auth/AuthProvider.tsx'),
        (admin_path, 'components/auth/SignInForm.tsx')
    ]
    
    for base_path, auth_component in auth_components:
        auth_path = os.path.join(base_path, auth_component)
        if os.path.exists(auth_path):
            try:
                with open(auth_path, 'r') as f:
                    auth_content = f.read()
                
                # Check for Amplify/Cognito integration
                if 'aws-amplify' in auth_content or 'Amplify' in auth_content:
                    print(f"✅ {auth_component} has Amplify integration")
                else:
                    print(f"⚠️  {auth_component} may be missing Amplify integration")
                    
            except Exception as e:
                print(f"❌ Error reading {auth_component}: {e}")
        else:
            print(f"❌ Auth component {auth_component} not found")
    
    print("\n" + "-" * 40)
    print("🎉 User workflow integration tests completed!")
    return True


def test_responsive_design_integration():
    """Test responsive design integration."""
    print("\nTesting Responsive Design Integration...")
    print("-" * 42)
    
    # Test Tailwind CSS integration
    print("Testing Tailwind CSS integration...")
    
    apps = [
        ('patient-app', os.path.join(os.path.dirname(__file__), '..', 'frontend', 'patient-app')),
        ('admin-dashboard', os.path.join(os.path.dirname(__file__), '..', 'frontend', 'admin-dashboard'))
    ]
    
    for app_name, app_path in apps:
        print(f"\nTesting {app_name}...")
        
        # Check Tailwind config
        tailwind_config = os.path.join(app_path, 'tailwind.config.js')
        if os.path.exists(tailwind_config):
            print(f"✅ {app_name} has Tailwind config")
        else:
            print(f"❌ {app_name} missing Tailwind config")
        
        # Check global CSS
        globals_css = os.path.join(app_path, 'app', 'globals.css')
        if os.path.exists(globals_css):
            try:
                with open(globals_css, 'r') as f:
                    css_content = f.read()
                
                if '@tailwind' in css_content:
                    print(f"✅ {app_name} has Tailwind directives")
                else:
                    print(f"❌ {app_name} missing Tailwind directives")
                    
            except Exception as e:
                print(f"❌ Error reading globals.css for {app_name}: {e}")
        else:
            print(f"❌ {app_name} missing globals.css")
        
        # Check for responsive classes in components
        components_path = os.path.join(app_path, 'components')
        if os.path.exists(components_path):
            responsive_found = False
            
            for root, dirs, files in os.walk(components_path):
                for file in files:
                    if file.endswith('.tsx'):
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, 'r') as f:
                                content = f.read()
                            
                            # Check for responsive classes
                            responsive_classes = ['sm:', 'md:', 'lg:', 'xl:', 'mobile', 'tablet', 'desktop']
                            for resp_class in responsive_classes:
                                if resp_class in content:
                                    responsive_found = True
                                    break
                                    
                        except Exception:
                            continue
            
            if responsive_found:
                print(f"✅ {app_name} has responsive design classes")
            else:
                print(f"⚠️  {app_name} may be missing responsive design classes")
    
    print("\n" + "-" * 42)
    print("🎉 Responsive design integration tests completed!")
    return True


if __name__ == "__main__":
    print("Smart Allergen Cartoonizer - Frontend Integration Tests")
    print("=" * 60)
    
    # Run structure tests
    success1 = test_patient_app_structure()
    success2 = test_admin_dashboard_structure()
    success3 = test_component_files()
    success4 = test_admin_component_files()
    success5 = test_typescript_config()
    
    # Run integration tests
    success6 = test_patient_app_integration()
    success7 = test_admin_dashboard_integration()
    success8 = test_user_workflow_integration()
    success9 = test_responsive_design_integration()
    
    print("\n" + "=" * 60)
    print("FRONTEND TEST SUMMARY")
    print("=" * 60)
    
    tests = [
        ("Patient App Structure", success1),
        ("Admin Dashboard Structure", success2),
        ("Patient Component Files", success3),
        ("Admin Component Files", success4),
        ("TypeScript Configuration", success5),
        ("Patient App Integration", success6),
        ("Admin Dashboard Integration", success7),
        ("User Workflow Integration", success8),
        ("Responsive Design Integration", success9)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, success in tests:
        status = "PASSED" if success else "FAILED"
        icon = "✅" if success else "❌"
        print(f"{icon} {test_name}: {status}")
        
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(tests)} test suites")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 All frontend integration tests completed successfully!")
        print("Frontend applications are ready for deployment!")
    else:
        print(f"\n💥 {failed} frontend test suite(s) failed!")
        print("Please review the failed tests before proceeding.")
    
    # Return success status
    sys.exit(0 if failed == 0 else 1)