import React from 'react';
import { CheckCircle, Calendar, Clock, User, Mail, Phone } from 'lucide-react';
import './AppointmentConfirmation.css';

const AppointmentConfirmation = ({ details }) => {
  if (!details || !details.details) return null;

  const appointment = details.details;

  return (
    <div className="confirmation-banner">
      <div className="confirmation-content">
        <div className="confirmation-header">
          <CheckCircle className="success-icon" size={24} />
          <h3>Appointment Confirmed!</h3>
        </div>

        <div className="confirmation-details">
          <div className="detail-item">
            <Calendar size={18} />
            <span>{appointment.date}</span>
          </div>
          <div className="detail-item">
            <Clock size={18} />
            <span>{appointment.start_time} - {appointment.end_time}</span>
          </div>
          <div className="detail-item">
            <User size={18} />
            <span>{appointment.patient_name}</span>
          </div>
        </div>

        <div className="confirmation-code">
          <strong>Confirmation Code:</strong> {details.confirmation_code}
        </div>
      </div>
    </div>
  );
};

export default AppointmentConfirmation;
