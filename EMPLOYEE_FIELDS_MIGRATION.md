# Employee Information Enhancement - Migration Instructions

## New Fields Added to Employee Model

The following fields have been added to the Employee model:

### Contact Information
- `email` - Email address
- `phone_number` - Contact phone number
- `address` - Complete address

### Emergency Contact
- `emergency_contact_name` - Emergency contact person name
- `emergency_contact_number` - Emergency contact phone
- `emergency_contact_relationship` - Relationship to employee

### Employment Details
- `date_hired` - Date when employee was hired
- `employment_status` - Employment status (Regular, Probationary, Contractual, Part Time)
- `daily_rate` - Daily rate in pesos

### Additional Information
- `skills` - Employee skills and specializations
- `notes` - Additional notes about the employee

## How to Apply Changes

### 1. Create and Run Migrations

Open your terminal in the project directory and run:

```powershell
# Create the migration file
python manage.py makemigrations

# Apply the migration to the database
python manage.py migrate
```

### 2. Verify Changes

After migration, you should see output like:
```
Migrations for 'inventory':
  inventory/migrations/0005_auto_...py
    - Add field email to employee
    - Add field phone_number to employee
    - Add field address to employee
    ... (and more)
```

### 3. Test the Changes

1. Go to the Employee List page
2. Click "Add Employee" or edit an existing employee
3. You should see all the new fields organized in sections:
   - Basic Information
   - Contact Information
   - Emergency Contact
   - Employment Details
   - Skills & Notes
   - Status Checkboxes

4. View an employee detail page to see the enhanced layout with all information

## Notes

- All new fields are optional (nullable) so existing employee records won't break
- The form is now organized into logical sections for better UX
- Employee detail page now shows comprehensive information in an organized layout
- Daily rate is stored in decimal format for accurate calculations

## Rollback (if needed)

If you need to revert these changes:

```powershell
# Find the migration number
python manage.py showmigrations inventory

# Rollback to previous migration (replace 0004 with your previous migration)
python manage.py migrate inventory 0004
```
