from flask import Flask, render_template, request, redirect, url_for, flash
from database import (
    init_db, get_all_events, get_event, create_event,
    get_registration_count, register_for_event, get_registrations,
    delete_event, delete_registration
)

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

@app.route('/')
def index():
    events = get_all_events()
    events_with_availability = []
    for event in events:
        registered = get_registration_count(event['id'])
        available = event['capacity'] - registered
        events_with_availability.append({
            'event': event,
            'registered': registered,
            'available': available
        })
    return render_template('index.html', events=events_with_availability)

@app.route('/register/<int:event_id>', methods=['GET', 'POST'])
def register(event_id):
    event = get_event(event_id)
    if not event:
        flash('Event not found.', 'error')
        return redirect(url_for('index'))
    
    registered = get_registration_count(event_id)
    available = event['capacity'] - registered
    
    if request.method == 'POST':
        if available <= 0:
            flash('Sorry, this event is fully booked.', 'error')
            return redirect(url_for('index'))
        
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        
        if not name or not email:
            flash('Name and email are required.', 'error')
            return render_template('register.html', event=event, available=available)
        
        success, message = register_for_event(event_id, name, email, phone)
        if success:
            return render_template('success.html', event=event, name=name)
        else:
            flash(message, 'error')
            return render_template('register.html', event=event, available=available)
    
    return render_template('register.html', event=event, available=available)

@app.route('/admin')
def admin():
    events = get_all_events()
    events_data = []
    for event in events:
        registrations = get_registrations(event['id'])
        events_data.append({
            'event': event,
            'registrations': registrations,
            'count': len(registrations)
        })
    return render_template('admin.html', events_data=events_data)

@app.route('/admin/create-event', methods=['POST'])
def create_event_route():
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    date = request.form.get('date', '').strip()
    venue = request.form.get('venue', '').strip()
    capacity = request.form.get('capacity', 0, type=int)
    
    if not all([name, date, venue]) or capacity <= 0:
        flash('All fields are required and capacity must be positive.', 'error')
    else:
        create_event(name, description, date, venue, capacity)
        flash('Event created successfully!', 'success')
    
    return redirect(url_for('admin'))

@app.route('/admin/delete-event/<int:event_id>', methods=['POST'])
def delete_event_route(event_id):
    delete_event(event_id)
    flash('Event deleted.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/delete-registration/<int:reg_id>', methods=['POST'])
def delete_registration_route(reg_id):
    delete_registration(reg_id)
    flash('Registration removed.', 'success')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
