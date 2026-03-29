"""
Soundscape Routes for AI LifeOS
Ambient focus music and soundscapes
"""
from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash
from flask_login import login_required, current_user
from app import db
from app.models.soundscape import Soundscape, DEFAULT_PRESETS

soundscape_bp = Blueprint('soundscape', __name__, url_prefix='/soundscape')


@soundscape_bp.route('/')
@login_required
def index():
    """Soundscape library"""
    # Get user's custom soundscapes
    user_soundscapes = Soundscape.query.filter_by(
        user_id=current_user.id,
        is_preset=False
    ).all()
    
    # Get default presets (create if not exist)
    presets = Soundscape.query.filter_by(is_preset=True).all()
    if not presets:
        # Create default presets
        for preset_data in DEFAULT_PRESETS:
            preset = Soundscape(
                user_id=current_user.id,
                **preset_data
            )
            db.session.add(preset)
        db.session.commit()
        presets = Soundscape.query.filter_by(is_preset=True).all()
    
    return render_template('soundscape/index.html',
                           presets=presets,
                           user_soundscapes=user_soundscapes)


@soundscape_bp.route('/play/<int:soundscape_id>')
@login_required
def play(soundscape_id):
    """Play a soundscape"""
    soundscape = Soundscape.query.get_or_404(soundscape_id)
    
    if soundscape.user_id != current_user.id and not soundscape.is_preset:
        flash('Unauthorized', 'danger')
        return redirect(url_for('soundscape.index'))
    
    return render_template('soundscape/player.html', soundscape=soundscape)


@soundscape_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create custom soundscape"""
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description', '')
        
        soundscape = Soundscape(
            user_id=current_user.id,
            name=name,
            description=description,
            rain_volume=int(request.form.get('rain_volume', 0)),
            thunder_volume=int(request.form.get('thunder_volume', 0)),
            wind_volume=int(request.form.get('wind_volume', 0)),
            birds_volume=int(request.form.get('birds_volume', 0)),
            fire_volume=int(request.form.get('fire_volume', 0)),
            waves_volume=int(request.form.get('waves_volume', 0)),
            forest_volume=int(request.form.get('forest_volume', 0)),
            cafe_volume=int(request.form.get('cafe_volume', 0)),
            white_noise_volume=int(request.form.get('white_noise_volume', 0)),
            is_preset=False
        )
        
        db.session.add(soundscape)
        db.session.commit()
        
        flash('Soundscape created!', 'success')
        return redirect(url_for('soundscape.index'))
    
    return render_template('soundscape/create.html')


@soundscape_bp.route('/api/<int:soundscape_id>')
@login_required
def get_soundscape(soundscape_id):
    """Get soundscape data as JSON"""
    soundscape = Soundscape.query.get_or_404(soundscape_id)
    return jsonify(soundscape.to_dict())


@soundscape_bp.route('/delete/<int:soundscape_id>', methods=['POST'])
@login_required
def delete(soundscape_id):
    """Delete custom soundscape"""
    soundscape = Soundscape.query.get_or_404(soundscape_id)
    
    if soundscape.is_preset:
        flash('Cannot delete preset soundscapes', 'danger')
        return redirect(url_for('soundscape.index'))
    
    if soundscape.user_id != current_user.id:
        flash('Unauthorized', 'danger')
        return redirect(url_for('soundscape.index'))
    
    db.session.delete(soundscape)
    db.session.commit()
    
    flash('Soundscape deleted', 'success')
    return redirect(url_for('soundscape.index'))
